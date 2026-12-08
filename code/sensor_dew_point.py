"""Sensors: show the dew point on the Sense HAT, flash when condensation appears.

Exam Dec 2021, Ex. 2:
    Dew point [ºC] = air temperature [ºC] - (100 - RH [%]) / 5
    If the air temperature reaches the dew point, the text must flash.

Note: with this formula  temperature - dew point = (100 - RH) / 5,
so the temperature reaches the dew point only at RH = 100 %.
To see it flash, breathe on the sensor, or run with  --test  (forces 100 %).

Run:  python3 sensor_dew_point.py          (Ctrl+C to stop)
"""
import sys
import time

try:
    from sense_hat import SenseHat
except ImportError:
    from fake_sense_hat import SenseHat

WHITE, RED, BLACK = (255, 255, 255), (255, 0, 0), (0, 0, 0)
FLASHES = 3

sense = SenseHat()
test_mode = "--test" in sys.argv


def dew_point(temperature, humidity):
    return temperature - (100 - humidity) / 5


def show_normal(text):
    print(text)
    sense.show_message(text, scroll_speed=0.06, text_colour=WHITE)


def show_flashing(text):
    print(f"\033[5;31m{text}  CONDENSATION!\033[0m")        # blinking red in the terminal
    for _ in range(FLASHES):
        sense.show_message(text, scroll_speed=0.05, text_colour=RED, back_colour=BLACK)
        sense.clear(RED)          # whole matrix on ...
        time.sleep(0.3)
        sense.clear()             # ... and off = flashing
        time.sleep(0.3)


try:
    while True:
        temperature = sense.get_temperature()
        humidity = 100.0 if test_mode else sense.get_humidity()
        dew = dew_point(temperature, humidity)
        text = f"Dew {dew:.1f}C"
        if temperature <= dew:            # air temperature reached the dew point
            show_flashing(text)
        else:
            show_normal(f"{text}  (T {temperature:.1f}C, RH {humidity:.0f}%)")
        time.sleep(1)
except KeyboardInterrupt:
    print("\nStopped.")
finally:
    sense.clear()
