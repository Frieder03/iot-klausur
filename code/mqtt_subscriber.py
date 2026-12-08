"""MQTT subscriber: receive the JSON, print its fields, optionally light the LEDs.

Exam Dec 2019, Ex. 1A: show the received values             -> as it is
Exam Dec 2019, Ex. 1B: LED on for 2 s for every message     -> LED_SECONDS = 2
Exam Dec 2021, Ex. 3:  show the temperature data            -> as it is
Session 8, Ex. E:      colour by temperature                -> COLOUR_BY_TEMPERATURE = True

Run (second terminal):  python3 mqtt_subscriber.py
Test a broken message:  mosquitto_pub -h test.mosquitto.org -t ETSIDI/friederbunne/data -m hello
"""
import json
import threading

try:
    from sense_hat import SenseHat
except ImportError:
    from fake_sense_hat import SenseHat

import config
from mqtt_client import new_client

TOPIC = f"{config.TOPIC}/#"     # "#" = all subtopics (data and status)
LED_SECONDS = 0                 # 2019 Ex. 1B: 2 -> LEDs on for 2 s per message
COLOUR_BY_TEMPERATURE = False   # blue < 18 ºC, green 18-26 ºC, red > 26 ºC

GREEN, BLUE, RED = (0, 255, 0), (0, 0, 255), (255, 0, 0)

sense = SenseHat()
_lock = threading.Lock()
_off_timer = None


def leds_on_for(seconds, colour=GREEN):
    """Switch the matrix on and off again after `seconds`, without blocking MQTT.

    A new message restarts the time, so the LEDs stay on while messages keep coming.
    (With a GPIO LED instead:  LED(17).blink(on_time=2, n=1)  from gpiozero.)
    """
    global _off_timer
    with _lock:
        if _off_timer is not None:
            _off_timer.cancel()
        sense.clear(colour)
        _off_timer = threading.Timer(seconds, leds_off)
        _off_timer.daemon = True
        _off_timer.start()


def leds_off():
    with _lock:
        sense.clear()


def colour_for(temperature):
    if temperature < 18:
        return BLUE
    if temperature <= 26:
        return GREEN
    return RED


def on_connect(client, userdata, flags, reason_code, properties=None):
    print(f"Connected to {config.BROKER}: {reason_code}")
    # subscribe here, so the subscription is renewed after a reconnect
    client.subscribe(TOPIC, qos=1)
    print(f"Listening on {TOPIC} ... (Ctrl+C to stop)")


def on_message(client, userdata, message):
    text = message.payload.decode("utf-8", errors="replace")
    if not message.topic.endswith("/data"):
        print(f"[{message.topic}] {text}")
        return
    try:
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("not a JSON object")
    except ValueError as error:              # json.JSONDecodeError is a ValueError
        print(f"[{message.topic}] ignored, invalid JSON: {text!r} ({error})")
        return

    print(f"[{message.topic}]")
    for key, value in data.items():
        print(f"  {key}: {value}")

    temperature = data.get("temperature")
    if COLOUR_BY_TEMPERATURE and isinstance(temperature, (int, float)):
        sense.clear(colour_for(temperature))
    elif LED_SECONDS:
        leds_on_for(LED_SECONDS)


client = new_client()
client.on_connect = on_connect
client.on_message = on_message
client.connect(config.BROKER, config.PORT, 60)

try:
    client.loop_forever()        # blocks; only the callbacks run
except KeyboardInterrupt:
    print("\nStopped.")
finally:
    client.disconnect()
    sense.clear()
