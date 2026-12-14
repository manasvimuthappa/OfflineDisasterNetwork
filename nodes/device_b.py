import socket
import json
import os
import sys
import threading
import queue
import itertools

sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from network.routing import (
    consume_battery,
    select_best_route,
    is_device_online
)

from network.config import MESSAGE_PRIORITY

HOST = "127.0.0.1"
PORT = 5002

message_queue = queue.PriorityQueue()
counter = itertools.count()


def send_to_device(port, message):

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.settimeout(5)

    try:
        client.connect((HOST, port))
        client.sendall(json.dumps(message).encode())

        response = client.recv(4096).decode()

        return json.loads(response)

    finally:
        client.close()


def process_broadcast(message):

    delivered = []

    # Send broadcast to Device C
    if is_device_online(5003):

        try:
            copy_message = json.loads(json.dumps(message))
            copy_message["path"] = ["A", "B"]

            response = send_to_device(5003, copy_message)

            if response.get("status") == "BROADCAST_RECEIVED":
                delivered.append("C")

        except (ConnectionError, socket.timeout, OSError):
            print("Device C could not receive broadcast.")

    # Send broadcast to Device D
    if is_device_online(5004):

        try:
            copy_message = json.loads(json.dumps(message))
            copy_message["path"] = ["A", "B"]

            response = send_to_device(5004, copy_message)

            if response.get("status") == "BROADCAST_RECEIVED":
                delivered.append("D")

        except (ConnectionError, socket.timeout, OSError):
            print("Device D could not receive broadcast.")

    if delivered:

        return {
            "status": "BROADCAST_SENT",
            "path": ["A", "B"] + delivered
        }

    return {
        "status": "FAILED",
        "path": ["A", "B"]
    }


def process_message(connection, message):

    client = None

    try:

        print("\n========== MESSAGE PROCESSING ==========")

        print("Message ID:", message["message_id"])
        print("Priority:", message["priority"])
        print("Message:", message["content"])

        if not consume_battery("B"):

            print("Device B battery exhausted!")

            connection.sendall(
                json.dumps({"status": "FAILED"}).encode()
            )

            return

        # Broadcast handling
        if message["mode"] == "BROADCAST":

            print("Broadcast message detected!")

            acknowledgement = process_broadcast(message)

            connection.sendall(
                json.dumps(acknowledgement).encode()
            )

            return

        # Smart routing
        best_route = select_best_route()

        if best_route is None:

            print("No available route!")

            connection.sendall(
                json.dumps({"status": "FAILED"}).encode()
            )

            return

        print("Selected Route:", " -> ".join(["A", "B"] + best_route))

        next_device = best_route[0]

        destination_port = 5003 if next_device == "C" else 5004

        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(8)

        client.connect((HOST, destination_port))

        message["path"].append("B")

        client.sendall(json.dumps(message).encode())

        response = client.recv(4096).decode()

        connection.sendall(response.encode())

        print("Message forwarding completed!")

    except (ConnectionError, socket.timeout, OSError, json.JSONDecodeError) as error:

        print("Message delivery failed:", error)

        try:
            connection.sendall(
                json.dumps({"status": "FAILED"}).encode()
            )
        except OSError:
            pass

    finally:

        if client:
            client.close()


def priority_worker():

    while True:

        priority, order, connection, message = message_queue.get()

        try:
            process_message(connection, message)

        finally:
            connection.close()
            message_queue.task_done()


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

server.bind((HOST, PORT))
server.listen(10)

print("Device B (Smart Relay) is online...")
print("Priority queue is active...")

worker = threading.Thread(
    target=priority_worker,
    daemon=True
)

worker.start()


while True:

    connection, address = server.accept()

    try:

        data = connection.recv(4096).decode()

        message = json.loads(data)

        priority = MESSAGE_PRIORITY.get(
            message.get("priority", "NORMAL"),
            1
        )

        message_queue.put((
            priority,
            next(counter),
            connection,
            message
        ))

        print(
            f"Message {message['message_id']} "
            f"added to priority queue."
        )

    except (json.JSONDecodeError, KeyError, OSError) as error:

        print("Invalid incoming message:", error)
        connection.close()