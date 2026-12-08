"""MQTT actuator: switch the LED matrix with commands and report the state.

Session 8, Ex. B. Subscribes to ETSIDI/<id>/led/set:
    ON  -> matrix white      OFF -> matrix off      anything else -> warning
After each change the real state is published (retained) to ETSIDI/<id>/led/status.
Extra commands: RED, GREEN, BLUE, or any text after "TEXT " is scrolled.

Run:   python3 mqtt_led_command.py
Test:  mosquitto_pub -h test.mosquitto.org -t ETSIDI/friederbunne/led/set -m ON
"""
try:
    from sense_hat import SenseHat
except ImportError:
    from fake_sense_hat import SenseHat

import config
from mqtt_client import new_client

TOPIC_SET = f"{config.TOPIC}/led/set"
TOPIC_STATUS = f"{config.TOPIC}/led/status"
COLOURS = {"ON": (255, 255, 255), "RED": (255, 0, 0), "GREEN": (0, 255, 0), "BLUE": (0, 0, 255)}

sense = SenseHat()


def on_connect(client, userdata, flags, reason_code, properties=None):
    print(f"Connected to {config.BROKER}: {reason_code}")
    client.subscribe(TOPIC_SET, qos=1)
    print(f"Waiting for commands on {TOPIC_SET}")


def on_message(client, userdata, message):
    command = message.payload.decode("utf-8", errors="replace").strip()
    upper = command.upper()
    if upper == "OFF":
        sense.clear()
        state = "OFF"
    elif upper in COLOURS:
        sense.clear(COLOURS[upper])
        state = upper
    elif upper.startswith("TEXT "):
        sense.show_message(command[5:])
        state = "TEXT"
    else:
        print(f"Warning: unknown command {command!r}")
        return
    print(f"LED matrix: {state}")
    client.publish(TOPIC_STATUS, state, qos=1, retain=True)


client = new_client()
client.on_connect = on_connect
client.on_message = on_message
client.connect(config.BROKER, config.PORT, 60)
try:
    client.loop_forever()
except KeyboardInterrupt:
    print("\nStopped.")
finally:
    client.disconnect()
    sense.clear()
