"""Stand-in for the Sense HAT, so every program also runs on a laptop.

The programs import it only when the real `sense_hat` library is missing.
LED output is printed to the terminal. Force sensor values with environment
variables, e.g.  FAKE_TEMP=10 python3 mqtt_publisher.py
"""
import collections
import os
import random
import time

InputEvent = collections.namedtuple("InputEvent", "timestamp direction action")


def _value(name, low, high):
    forced = os.environ.get(name)
    return float(forced) if forced else round(random.uniform(low, high), 2)


class _Stick:
    def get_events(self):
        return []

    def wait_for_event(self, emptybuffer=False):
        input("[fake joystick] press Enter for a 'middle' press ")
        return InputEvent(time.time(), "middle", "pressed")


class SenseHat:
    def __init__(self):
        self.rotation = 0
        self.low_light = False
        self.stick = _Stick()
        print("[fake Sense HAT] no real board, values are simulated")

    # ----- environmental sensors -----
    def get_temperature(self):
        return _value("FAKE_TEMP", 20, 30)

    get_temperature_from_humidity = get_temperature
    get_temperature_from_pressure = get_temperature

    def get_humidity(self):
        return _value("FAKE_HUMIDITY", 35, 60)

    def get_pressure(self):
        return _value("FAKE_PRESSURE", 1005, 1020)

    # ----- IMU -----
    def get_accelerometer_raw(self):
        return {"x": _value("FAKE_AX", -0.05, 0.05), "y": _value("FAKE_AY", -0.05, 0.05),
                "z": _value("FAKE_AZ", 0.95, 1.05)}

    def get_orientation(self):
        return {"pitch": _value("FAKE_PITCH", 0, 5), "roll": _value("FAKE_ROLL", 0, 5),
                "yaw": _value("FAKE_YAW", 0, 360)}

    get_accelerometer = get_orientation
    get_orientation_degrees = get_orientation

    def get_compass(self):
        return _value("FAKE_COMPASS", 0, 360)

    # ----- LED matrix -----
    def set_rotation(self, r=0, redraw=True):
        if r not in (0, 90, 180, 270):
            raise ValueError("Rotation must be 0, 90, 180 or 270 degrees")
        self.rotation = r
        print(f"[fake LED] rotation = {r}")

    def show_message(self, text_string, scroll_speed=0.1, text_colour=(255, 255, 255),
                     back_colour=(0, 0, 0)):
        print(f"[fake LED] message {text_string!r} colour {tuple(text_colour)} "
              f"on {tuple(back_colour)}")

    def show_letter(self, s, text_colour=(255, 255, 255), back_colour=(0, 0, 0)):
        print(f"[fake LED] letter {s!r} colour {tuple(text_colour)}")

    def clear(self, *colour):
        print(f"[fake LED] clear {colour[0] if len(colour) == 1 else colour or ''}")

    def set_pixel(self, x, y, *colour):
        print(f"[fake LED] pixel ({x},{y}) = {colour[0] if len(colour) == 1 else colour}")

    def set_pixels(self, pixel_list):
        print(f"[fake LED] {len(pixel_list)} pixels set")
