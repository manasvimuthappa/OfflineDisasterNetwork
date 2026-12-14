import socket
import json
import os
import sys

sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from network.routing import consume_battery

HOST = "127.0.0.1"
PORT = 5004

received_messages = set()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

server.bind((HOST, PORT))
server.listen(5)

print("Device D is online and waiting for messages...")


while True:

    connection, address = server.accept()

    with connection:

        try:

            data = connection.recv(4096).decode()
            message = json.loads(data)

            msg_id = message["message_id"]

            if msg_id in received_messages:

                status = "DUPLICATE"

                print("Duplicate message ignored:", msg_id)

            elif not consume_battery("D"):

                status = "FAILED"

                print("Device D battery exhausted!")

            else:

                received_messages.add(msg_id)

                message["path"].append("D")

                if message.get("mode") == "BROADCAST":

                    status = "BROADCAST_RECEIVED"

                    print("\n========== BROADCAST RECEIVED ==========")

                else:

                    status = "DELIVERED"

                    print("\n========== MESSAGE RECEIVED ==========")

                print("Message ID:", msg_id)
                print("Priority:", message.get("priority"))
                print("Message:", message["content"])
                print("Path:", " -> ".join(message["path"]))
                print("Status:", status)

            acknowledgement = {
                "message_id": msg_id,
                "status": status,
                "path": message["path"]
            }

            connection.sendall(
                json.dumps(acknowledgement).encode()
            )

        except (KeyError, json.JSONDecodeError, OSError) as error:

            print("Invalid message:", error)

            connection.sendall(
                b'{"status":"FAILED"}'
            )