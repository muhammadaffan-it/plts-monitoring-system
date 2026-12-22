
import argparse
import random
import time
import requests
from datetime import datetime

API_URL = "http://127.0.0.1:8000/api/monitoring"

INTERVAL = 5

TOWERS = [
    {"id": 1, "name": "Tower 1"},
    {"id": 2, "name": "Tower 2"},
    {"id": 3, "name": "Tower 3"}
]


# Menghasilkan data simulasi PLTS
def generate_data(tower_id):

    battery_voltage = round(
        random.uniform(12.0, 14.4), 2
    )

    pv_voltage = round(
        random.uniform(17.0, 22.0), 2
    )

    charging_current = round(
        random.uniform(1.0, 8.0), 2
    )

    # Simulasi status pengisian
    if battery_voltage < 12.2:
        status = "Low Battery"

    elif battery_voltage >= 14.2:
        status = "Full"
        charging_current = round(
            random.uniform(0.0, 0.5), 2
        )

    else:
        status = "Charging"

    charging_power = round(
        battery_voltage * charging_current, 2
    )

    return {
        "tower_id": tower_id,
        "battery_voltage": battery_voltage,
        "pv_voltage": pv_voltage,
        "charging_current": charging_current,
        "charging_power": charging_power,
        "status": status
    }


# Mengirim data ke server FastAPI
def send_data(tower):

    data = generate_data(tower["id"])

    current_time = datetime.now().strftime(
        "%H:%M:%S"
    )

    try:
        response = requests.post(
            API_URL,
            json=data,
            timeout=5
        )

        if response.status_code == 201:

            print(
                f"[{current_time}] "
                f"{tower['name']} | "
                f"Battery: {data['battery_voltage']} V | "
                f"PV: {data['pv_voltage']} V | "
                f"Current: {data['charging_current']} A | "
                f"Power: {data['charging_power']} W | "
                f"Status: {data['status']} | "
                f"SUCCESS (201)"
            )

        else:
            print(
                f"[{current_time}] "
                f"{tower['name']} | "
                f"FAILED ({response.status_code})"
            )

    except requests.exceptions.RequestException as e:

        print(
            f"[{current_time}] "
            f"{tower['name']} | "
            f"Connection error: {e}"
        )


# Program utama simulator
def main():

    parser = argparse.ArgumentParser(
        description="Simulator Monitoring PLTS"
    )

    parser.add_argument(
        "--towers",
        nargs="+",
        type=int,
        choices=[1, 2, 3],
        default=[1, 2, 3]
    )

    args = parser.parse_args()

    active_towers = [
        tower for tower in TOWERS
        if tower["id"] in args.towers
    ]

    print("Tower aktif:", args.towers)
    print("=" * 65)
    print("PLTS MONITORING SYSTEM")
    print("ACADEMIC PROTOTYPE")
    print("3 TOWER DATA SIMULATOR")
    print("MODE: SIMULATION")
    print("=" * 65)

    try:

        while True:

            for tower in active_towers:
                send_data(tower)

            print("-" * 65)

            time.sleep(INTERVAL)

    except KeyboardInterrupt:

        print("\nSimulator dihentikan.")


if __name__ == "__main__":
    main()
