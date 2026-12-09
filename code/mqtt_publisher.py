"""MQTT publisher: send the JSON from json_message.py.

Exam Dec 2019, Ex. 1A: send a JSON with a name and a float value
    -> change build_message() in json_message.py, set SEND_ONLY_BELOW = None
Exam Dec 2021, Ex. 3: send the JSON only when the temperature drops below 12 ºC
    -> SEND_ONLY_BELOW = 12

Run:            python3 mqtt_publisher.py
Watch it:       mosquitto_sub -h test.mosquitto.org -t "ETSIDI/friederbunne/#" -v
Test the 12 ºC rule without cold:  FAKE_TEMP=10 python3 mqtt_publisher.py (laptop)
"""
import json
import time

import config
from json_message import build_message
from mqtt_client import new_client

TOPIC = f"{config.TOPIC}/data"
PERIOD_S = 1             # seconds between measurements
SEND_ONLY_BELOW = None   # e.g. 12 -> only publish when temperature < 12 ºC
                         # (the Sense HAT reads ~30 ºC because of the CPU heat!)


def on_connect(client, userdata, flags, reason_code, properties=None):
    print(f"Connected to {config.BROKER}: {reason_code}")
    client.publish(f"{config.TOPIC}/status", "online", qos=1, retain=True)


client = new_client()
client.on_connect = on_connect
# Last Will: the broker publishes "offline" if this program dies without disconnecting
client.will_set(f"{config.TOPIC}/status", "offline", qos=1, retain=True)
client.connect(config.BROKER, config.PORT, 60)
client.loop_start()      # network loop in a background thread

try:
    while True:
        message = build_message()
        temperature = message.get("temperature")
        if SEND_ONLY_BELOW is None or (temperature is not None and temperature < SEND_ONLY_BELOW):
            client.publish(TOPIC, json.dumps(message), qos=1)
            print("sent    ", message)
        else:
            print(f"not sent ({temperature} ºC is not below {SEND_ONLY_BELOW} ºC)")
        time.sleep(PERIOD_S)
except KeyboardInterrupt:
    print("\nStopped.")
finally:
    if client.is_connected():   # without a connection publish() fails -> crash
        client.publish(f"{config.TOPIC}/status", "offline", qos=1, retain=True).wait_for_publish(2)
    client.disconnect()
    client.loop_stop()
