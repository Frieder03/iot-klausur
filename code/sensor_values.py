"""Sensors: read every Sense HAT sensor and react on the LED matrix.

Building blocks for a "Sensors" exercise (pick what the exam asks for):
  - all sensor values on the screen
  - matrix colour by temperature (blue < 18, green 18-26, red > 26 ºC)
  - joystick: middle button toggles between temperature and humidity
  - spirit level: one pixel moves with the tilt of the board

Run:  python3 sensor_values.py           (Ctrl+C to stop)
"""
import time

try:
    from sense_hat import SenseHat
except ImportError:
    from fake_sense_hat import SenseHat

BLUE, GREEN, RED, WHITE = (0, 0, 255), (0, 255, 0), (255, 0, 0), (255, 255, 255)
MODE = "level"   # "colour", "text" or "level"

sense = SenseHat()
show_humidity = False


def read_all():
    acc = sense.get_accelerometer_raw()          # in g, z is about 1 when the board lies flat
    ori = sense.get_orientation()                # pitch, roll, yaw in degrees
    return {
        "temperature": round(sense.get_temperature(), 1),    # ºC (too high: CPU heat)
        "humidity": round(sense.get_humidity(), 1),          # %
        "pressure": round(sense.get_pressure(), 1),          # mbar = hPa
        "accel_g": {axis: round(acc[axis], 3) for axis in "xyz"},
        "orientation_deg": {k: round(ori[k], 1) for k in ("pitch", "roll", "yaw")},
        "compass_deg": round(sense.get_compass(), 1),        # degrees to magnetic north
    }


def colour_for(temperature):
    if temperature < 18:
        return BLUE
    return GREEN if temperature <= 26 else RED


def spirit_level(acc):
    """Light one pixel: centre when the board is flat, it moves when it tilts."""
    x = min(7, max(0, round(3.5 + acc["x"] * 7)))
    y = min(7, max(0, round(3.5 + acc["y"] * 7)))
    sense.clear()
    sense.set_pixel(x, y, GREEN)


try:
    while True:
        values = read_all()
        print(values)

        for event in sense.stick.get_events():        # joystick, without blocking
            if event.action == "pressed" and event.direction == "middle":
                show_humidity = not show_humidity

        if MODE == "colour":
            sense.clear(colour_for(values["temperature"]))
        elif MODE == "text":
            if show_humidity:
                sense.show_message(f"{values['humidity']:.0f}%", text_colour=BLUE)
            else:
                sense.show_message(f"{values['temperature']:.1f}C", text_colour=RED)
        else:
            spirit_level(sense.get_accelerometer_raw())
        time.sleep(0.2 if MODE == "level" else 1)
except KeyboardInterrupt:
    print("\nStopped.")
finally:
    sense.clear()
