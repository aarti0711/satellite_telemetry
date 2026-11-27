import random
from datetime import datetime

SATELLITES = [
    "CH3-LM",
    "CH3-RV",
    "ADL1",
    "ASTROSAT"
]

def generate_live_telemetry():

    records = []

    for satellite in SATELLITES:

        record = {
            "timestamp": datetime.now(),
            "satellite_id": satellite,

            "battery_voltage": round(
                random.uniform(25, 30), 2
            ),

            "battery_current": round(
                random.uniform(1, 5), 2
            ),

            "temperature": round(
                random.uniform(10, 50), 2
            ),

            "payload_temperature": round(
                random.uniform(0, 55), 2
            ),

            "signal_strength": round(
                random.uniform(-100, -50), 2
            ),

            "cpu_usage": round(
                random.uniform(10, 95), 2
            ),

            "memory_usage": round(
                random.uniform(20, 90), 2
            ),

            "roll": round(random.uniform(-8, 8), 2),
            "pitch": round(random.uniform(-8, 8), 2),
            "yaw": round(random.uniform(-8, 8), 2),

            "data_source": "SIMULATED"
        }

        records.append(record)

    return records


if __name__ == "__main__":

    data = generate_live_telemetry()

    for item in data:
        print(item)