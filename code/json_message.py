"""JSON: print a message with time, city and temperature every second.

Exam Dec 2021, Ex. 1:
    {"time": "current time", "city": "your home town", "temperature": value from sensehat}

build_message() is reused by mqtt_publisher.py and thingspeak_upload.py.
Change the fields here and every program sends the new format.

Run:  python3 json_message.py
"""
import json
import time
from datetime import datetime

try:
    from sense_hat import SenseHat
except ImportError:                      # laptop without the Sense HAT library
    from fake_sense_hat import SenseHat

import config

sense = SenseHat()


def build_message():
    """Return the measurement as a Python dict (json.dumps turns it into text)."""
    return {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "city": config.CITY,
        "temperature": round(sense.get_temperature(), 1),
        # Exam 2019 format instead:  "name": "temp0", "value": 25.4
        # More sensors:  "humidity": round(sense.get_humidity(), 1),
        #                "pressure": round(sense.get_pressure(), 1),
    }


def show_fields(text):
    """Decode a JSON text and print every field on its own line."""
    data = json.loads(text)
    for key, value in data.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    try:
        while True:
            print(json.dumps(build_message()))
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopped.")
