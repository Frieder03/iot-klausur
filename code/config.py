"""Settings shared by all programs. Change them here, not in every file.

Secrets (ThingSpeak keys) are NOT stored in this file. Set them in the terminal:
    export TS_CHANNEL=1234567 TS_WRITE_KEY=ABC... TS_READ_KEY=XYZ...
"""
import os

MY_ID = "friederbunne"     # used in the MQTT topics
CITY = "Madrid"            # "your home town" -> change if the exam asks for it

# MQTT. Other public brokers: broker.hivemq.com, broker.emqx.io, or "localhost"
# if mosquitto runs on the Pi (sudo systemctl start mosquitto).
BROKER = os.environ.get("MQTT_BROKER", "test.mosquitto.org")
PORT = int(os.environ.get("MQTT_PORT", "1883"))
TOPIC = f"ETSIDI/{MY_ID}"  # the exam asks for a topic like "ETSIDI/ID"

# ThingSpeak (free account: at most ONE update every 15 s per channel)
TS_CHANNEL = os.environ.get("TS_CHANNEL", "")
TS_WRITE_KEY = os.environ.get("TS_WRITE_KEY", "")
TS_READ_KEY = os.environ.get("TS_READ_KEY", "")   # only needed for private channels

# Flask web server (port 5000 is taken by AirPlay on a Mac)
FLASK_PORT = int(os.environ.get("FLASK_PORT", "8080"))
