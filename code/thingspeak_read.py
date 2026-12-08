"""ThingSpeak: read the last message (REST, HTTP GET).

Exam Dec 2021, Ex. 4 (part 2): read the last message sent to your account.
Session 9, Ex. 2.2: show it on the Sense HAT          -> python3 thingspeak_read.py --led
Homework 2: average / min / max of the last entries   -> python3 thingspeak_read.py --stats 10

Before running:
    export TS_CHANNEL=1234567          (Channel ID, top of the channel page)
    export TS_READ_KEY=XXXXXXXX        (only for a private channel)
"""
import json
import sys

import requests

import config

BASE = f"https://api.thingspeak.com/channels/{config.TS_CHANNEL}"
# Other endpoints:
#   {BASE}/feeds.json?results=5        last 5 entries  -> {"channel": {...}, "feeds": [...]}
#   {BASE}/fields/1/last.json          last value of field 1
#   {BASE}/fields/1.json?results=10    only field 1


def get(path, **params):
    if config.TS_READ_KEY:
        params["api_key"] = config.TS_READ_KEY
    response = requests.get(BASE + path, params=params, timeout=10)
    if response.status_code != 200:
        raise SystemExit(f"HTTP {response.status_code}: {response.text[:200]} "
                         "(wrong channel ID or read key?)")
    return response.json()


def last_entry():
    entry = get("/feeds/last.json")     # one entry: {"created_at": ..., "field1": "23.4", ...}
    if entry == -1 or not entry:
        raise SystemExit("The channel has no data yet.")
    return entry


def stats(results):
    feeds = get("/feeds.json", results=results)["feeds"]
    # all values arrive as STRINGS -> float(); skip empty fields
    values = [(float(f["field1"]), f) for f in feeds if f.get("field1") not in (None, "")]
    if not values:
        raise SystemExit("No temperature values.")
    temps = [v for v, _ in values]
    top_value, top = max(values, key=lambda pair: pair[0])
    print(f"{len(temps)} values: average {sum(temps) / len(temps):.2f}, "
          f"min {min(temps):.2f}, max {top_value:.2f} "
          f"(entry {top['entry_id']} at {top['created_at']})")


if __name__ == "__main__":
    if not config.TS_CHANNEL:
        raise SystemExit("Set the channel first:  export TS_CHANNEL=...")
    if "--stats" in sys.argv:
        position = sys.argv.index("--stats")
        stats(int(sys.argv[position + 1]) if len(sys.argv) > position + 1 else 10)
        raise SystemExit
    entry = last_entry()
    print(json.dumps(entry, indent=2))
    print(f"Last temperature: {entry.get('field1')} ºC at {entry.get('created_at')}")
    if "--led" in sys.argv:
        try:
            from sense_hat import SenseHat
        except ImportError:
            from fake_sense_hat import SenseHat
        SenseHat().show_message(f"{float(entry['field1']):.1f}C")
