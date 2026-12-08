"""ThingSpeak: upload the JSON from json_message.py periodically (REST, HTTP POST).

Exam Dec 2021, Ex. 4 (part 1) and Dec 2019, Ex. 2 (same idea with Altair).

Before running, in the terminal:
    export TS_WRITE_KEY=XXXXXXXXXXXXXXXX      (channel -> "API Keys" -> Write API Key)
Channel fields: field1 = temperature, field2 = city, field3 = time
Run:  python3 thingspeak_upload.py

IMPORTANT: a free ThingSpeak channel accepts at most ONE update every 15 s.
If the exam asks for 5 s, faster updates are answered with "0" (= not stored).
Set PERIOD_S = 5 if required, and write that limit as a comment in your answer.
"""
import json
import time

import requests

import config
from json_message import build_message

URL = "https://api.thingspeak.com/update.json"
PERIOD_S = 15


def upload(message):
    """POST one entry. Returns the entry number, or None if it was not stored."""
    data = {
        "api_key": config.TS_WRITE_KEY,
        "field1": message["temperature"],
        "field2": message["city"],
        "field3": message["time"],
        "status": json.dumps(message),          # the whole JSON as text, too
    }
    response = requests.post(URL, data=data, timeout=10)
    # ThingSpeak answers 200 even when it rejects the data: then the body is "0"
    if response.status_code == 200 and response.text.strip() not in ("", "0", "-1"):
        return response.json().get("entry_id")
    print(f"  not stored: HTTP {response.status_code}, body {response.text!r}"
          f" (wrong key, or less than 15 s since the last update?)")
    return None


if __name__ == "__main__":
    if not config.TS_WRITE_KEY:
        raise SystemExit("Set the key first:  export TS_WRITE_KEY=...")
    try:
        while True:
            message = build_message()
            try:
                entry = upload(message)
                if entry:
                    print(f"uploaded entry {entry}: {message}")
            except requests.exceptions.RequestException as error:   # no network
                print(f"  network error: {error}")
            time.sleep(PERIOD_S)
    except KeyboardInterrupt:
        print("\nStopped.")
