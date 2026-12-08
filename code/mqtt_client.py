"""Create an MQTT client that works with paho-mqtt 1.x (apt on the Pi) and 2.x (pip).

The callbacks in the other files use this signature, valid for both versions:
    def on_connect(client, userdata, flags, reason_code, properties=None)
"""
import paho.mqtt.client as mqtt


def new_client():
    try:
        return mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)   # paho-mqtt 2.x
    except AttributeError:
        return mqtt.Client()                                   # paho-mqtt 1.x
