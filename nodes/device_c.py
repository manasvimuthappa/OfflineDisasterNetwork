import socket
import json
import os
import sys

sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from network.routing import consume_battery

HOST = "127.0.0.1"
PORT = 5003

received_broadcasts = set()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

server.bind((HOST, PORT))
server.listen(5)

print("Device C (Relay) is online...")


while True:

    connection, address = server.accept()

    with connection:

        client = None

        try:

            data = connection.recv(4096).decode()
            message = json.loads(data)

            msg_id = message["message_id"]

            print("\nMessage received from Device B")
            print("Message ID:", msg_id)

            if message.get("mode") == "BROADCAST":

                if msg_id in received_broadcasts:

                    status = "DUPLICATE"

                elif not consume_battery("C"):

                    status = "FAILED"

                else:

                    received_broadcasts.add(msg_id)

                    message["path"].append("C")

                    status = "BROADCAST_RECEIVED"

                    print("Broadcast received:", message["content"])

                acknowledgement = {
                    "message_id": msg_id,
                    "status": status,
                    "path": message["path"]
                }

                connection.sendall(
                    json.dumps(acknowledgement).encode()
                )

                continue

            # Normal unicast communication
            message["path"].append("C")

            if not consume_battery("C"):

                connection.sendall(
                    b'{"status":"FAILED"}'
                )

                continue

            print("Forwarding message to Device D...")

            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.settimeout(5)

            client.connect((HOST, 5004))

            client.sendall(json.dumps(message).encode())

            response = client.recv(4096).decode()

            connection.sendall(response.encode())

            print("Message forwarded successfully!")

        except (ConnectionError, socket.timeout, OSError, json.JSONDecodeError) as error:

            print("Forwarding failed:", error)

            connection.sendall(
                b'{"status":"FAILED"}'
            )

        finally:

            if client:
                client.close()