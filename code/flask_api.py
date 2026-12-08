"""REST API with Flask: the Raspberry Pi as a web server.

Exam Dec 2019, Ex. 3:  GET  /accelerometer          read the accelerometer in the browser
Exam Dec 2021, Ex. 5:  POST /rotation  angle=90     turn the LED matrix + test message
Session 10:            GET/POST /pin/<n>            read / switch a GPIO pin

Run:    python3 flask_api.py
Browser (GET):  http://<ip-of-the-pi>:8080/accelerometer      (IP:  hostname -I)
POST with curl (all three ways work):
    curl -X POST -H "Content-Type: application/json" -d '{"angle": 90}' http://<ip>:8080/rotation
    curl -X POST -d "angle=90" http://<ip>:8080/rotation
    curl -X POST "http://<ip>:8080/rotation?angle=90"
"""
import logging
from datetime import datetime

from flask import Flask, jsonify, render_template_string, request

try:
    from sense_hat import SenseHat
except ImportError:
    from fake_sense_hat import SenseHat

try:
    from gpiozero import LED
except ImportError:          # laptop: the /pin routes answer 503
    LED = None

import config

app = Flask(__name__)
sense = SenseHat()
_pins = {}                   # pin number -> gpiozero LED, created on first use

COLOURS = {"red": (255, 0, 0), "green": (0, 255, 0), "blue": (0, 0, 255),
           "white": (255, 255, 255), "off": (0, 0, 0)}

PAGE = """<!doctype html>
<title>{{ title }}</title>
<h1>{{ title }}</h1>
<p>Server time: {{ time }}</p>
<p>Temperature: {{ temperature }} ºC, humidity: {{ humidity }} %</p>
<ul>
  <li><a href="/sensors">GET /sensors</a></li>
  <li><a href="/accelerometer">GET /accelerometer</a></li>
  <li><a href="/rotation">GET /rotation</a></li>
</ul>
<form method="post" action="/rotation">
  Rotation: <select name="angle"><option>0</option><option>90</option>
  <option>180</option><option>270</option></select> <button>POST /rotation</button>
</form>
"""


def param(name):
    """Read a parameter from a JSON body, a form body, or the query string."""
    data = request.get_json(silent=True)
    if isinstance(data, dict) and name in data:
        return data[name]
    return request.values.get(name)       # form fields + ?name=value


def error(message, status=400):
    app.logger.warning(message)
    return jsonify({"error": message}), status


@app.get("/")
def index():
    # Jinja2 template; for a file use render_template("main.html", ...) + templates/main.html
    return render_template_string(
        PAGE, title="Raspberry Pi board", time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        temperature=round(sense.get_temperature(), 1), humidity=round(sense.get_humidity(), 1))


@app.get("/sensors")
def get_sensors():
    return jsonify({
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "temperature": round(sense.get_temperature(), 1),
        "humidity": round(sense.get_humidity(), 1),
        "pressure": round(sense.get_pressure(), 1),
    })


@app.get("/accelerometer")
def get_accelerometer():
    raw = sense.get_accelerometer_raw()        # acceleration in g on x, y, z
    angles = sense.get_accelerometer()         # pitch, roll, yaw in degrees
    return jsonify({
        "x": round(raw["x"], 3), "y": round(raw["y"], 3), "z": round(raw["z"], 3), "unit": "g",
        "pitch": round(angles["pitch"], 1), "roll": round(angles["roll"], 1),
        "yaw": round(angles["yaw"], 1),
    })


@app.get("/rotation")
def get_rotation():
    return jsonify({"angle": sense.rotation})


@app.post("/rotation")
def set_rotation():
    try:
        angle = int(param("angle"))
    except (TypeError, ValueError):
        return error("send the parameter angle: 0, 90, 180 or 270")
    if angle not in (0, 90, 180, 270):
        return error(f"angle must be 0, 90, 180 or 270, not {angle}")
    sense.set_rotation(angle)
    sense.show_message("Hi")                   # test message after turning
    app.logger.info("rotation set to %s", angle)
    return jsonify({"angle": angle, "message": "Hi"}), 200


@app.post("/message")
def show_message():
    text = param("text")
    colour = str(param("colour") or "white").lower()
    if not text:
        return error("send the parameter text")
    if colour not in COLOURS:
        return error(f"colour must be one of {sorted(COLOURS)}")
    sense.show_message(str(text), text_colour=COLOURS[colour])
    return jsonify({"shown": text, "colour": colour}), 200


@app.post("/matrix")
def set_matrix():
    colour = str(param("colour") or "").lower()
    if colour not in COLOURS:
        return error(f"colour must be one of {sorted(COLOURS)}")
    sense.clear(COLOURS[colour])
    return jsonify({"colour": colour}), 200


@app.get("/pin/<int:pin>")
def get_pin(pin):
    if LED is None:
        return error("gpiozero is not available", 503)
    if pin not in _pins:
        return error(f"pin {pin} was not set yet, use POST first", 404)
    return jsonify({"pin": pin, "value": int(_pins[pin].value)})


@app.post("/pin/<int:pin>")
def set_pin(pin):
    if LED is None:
        return error("gpiozero is not available", 503)
    value = str(param("value"))
    if value not in ("0", "1"):
        return error("value must be 0 or 1")
    if pin not in _pins:
        _pins[pin] = LED(pin)
    _pins[pin].on() if value == "1" else _pins[pin].off()
    return jsonify({"pin": pin, "value": int(value)}), 200


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s - %(levelname)s - %(message)s")
    # host="0.0.0.0": reachable from other computers, not only from the Pi itself
    app.run(host="0.0.0.0", port=config.FLASK_PORT, debug=False)
