import socket
import json
import uuid
import csv
import os
import sys
from datetime import datetime

sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from network.routing import consume_battery

HOST = "127.0.0.1"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY_FILE = os.path.join(ROOT, "message_history.csv")

print("\n===== EMERGENCY MESSAGE SENDER =====")

message = input("Enter emergency message: ")

message_id = input("Enter Message ID (Enter for new ID): ")

if not message_id:
    message_id = str(uuid.uuid4())

priority = input("Message Priority (SOS/NORMAL): ").strip().upper()

if priority not in ["SOS", "NORMAL"]:
    priority = "NORMAL"

mode = input("Delivery Type (UNICAST/BROADCAST): ").strip().upper()

if mode not in ["UNICAST", "BROADCAST"]:
    mode = "UNICAST"

data = {
    "message_id": message_id,
    "source": "A",
    "destination": "D",
    "content": message,
    "priority": priority,
    "mode": mode,
    "path": ["A"]
}

status = "FAILED"
path = ["A"]

try:

    if not consume_battery("A"):

        print("Device A has no battery!")

    else:

        # Try B first, then C, then D
        routes = [
            ("B", 5002),
            ("C", 5003),
            ("D", 5004)
        ]

        for device, port in routes:

            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.settimeout(8)

            try:

                print(f"\nTrying Device {device}...")

                client.connect((HOST, port))

                print(f"Connected to Device {device}!")

                if device == "B":
                    pass
                elif device == "C":
                    print("Device B unavailable. Using route A -> C -> D.")
                else:
                    print("Devices B and C unavailable. Using direct route A -> D.")

                client.sendall(json.dumps(data).encode())

                response = client.recv(4096).decode()

                acknowledgement = json.loads(response)

                status = acknowledgement.get("status", "FAILED")
                path = acknowledgement.get("path", ["A"])

                print("\n========== DELIVERY REPORT ==========")
                print("Message ID:", message_id)
                print("Priority:", priority)
                print("Delivery Type:", mode)
                print("Status:", status)
                print("Path:", path)

                break

            except (ConnectionError, socket.timeout, OSError, json.JSONDecodeError):

                print(f"Device {device} unavailable. Trying next route...")

            finally:

                client.close()

        if status == "FAILED":
            print("\nAll available routes failed.")

except Exception as error:

    print("\nDelivery failed:", error)

finally:

    file_exists = os.path.exists(HISTORY_FILE)

    with open(HISTORY_FILE, "a", newline="") as file:

        writer = csv.writer(file)

        if not file_exists or os.path.getsize(HISTORY_FILE) == 0:

            writer.writerow([
                "Message ID",
                "Message",
                "Status",
                "Path",
                "Date and Time",
                "Priority",
                "Delivery Type"
            ])

        writer.writerow([
            message_id,
            message,
            status,
            " ".join(path) if isinstance(path, list) else str(path),
            datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
            priority,
            mode
        ])

    print("\nMessage history saved successfully!")