import json
import os
import subprocess

from .config import BATTERY_CAPACITY, BATTERY_USAGE

BATTERY_FILE = os.path.join(
    os.path.dirname(__file__),
    "battery_status.json"
)


def get_battery():
    with open(BATTERY_FILE, "r") as file:
        return json.load(file)


def consume_battery(device):
    battery = get_battery()

    if battery[device] <= 0:
        print(f"Device {device} has no battery!")
        return False

    battery[device] = max(
        0,
        battery[device] - BATTERY_USAGE[device]
    )

    with open(BATTERY_FILE, "w") as file:
        json.dump(battery, file, indent=4)

    print(f"Device {device} battery: {battery[device]}%")

    return True


def reset_battery():
    battery = {
        device: BATTERY_CAPACITY
        for device in ["A", "B", "C", "D"]
    }

    with open(BATTERY_FILE, "w") as file:
        json.dump(battery, file, indent=4)


def is_device_online(port):
    command = (
        f"(Get-NetTCPConnection -State Listen "
        f"-LocalPort {port} -ErrorAction SilentlyContinue) -ne $null"
    )

    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True
    )

    return result.stdout.strip().lower() == "true"


def select_best_route():

    battery = get_battery()

    # Destination must be online and have battery
    if not is_device_online(5004) or battery["D"] <= 0:
        return None

    # Prefer the multi-hop route when C is healthy
    if (
        is_device_online(5003)
        and battery["C"] > 20
    ):
        return ["C", "D"]

    # Otherwise use the direct alternative route
    return ["D"]