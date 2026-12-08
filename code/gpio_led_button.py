"""GPIO without the Sense HAT: LED and button with gpiozero (Session 4).

Wiring (BCM numbers):  LED: GPIO 17 -> 330 Ω resistor -> long leg of the LED,
                            short leg -> GND
                       button: GPIO 2 -> button -> GND  (internal pull-up)
Pins of your own board: run  pinout  in the terminal.

Run:  python3 gpio_led_button.py   - the LED is on while the button is pressed,
                                     every press is counted.

Same with RPi.GPIO:
    import RPi.GPIO as GPIO
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(17, GPIO.OUT)
    GPIO.setup(2, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.output(17, GPIO.HIGH)          # on
    pressed = GPIO.input(2) == GPIO.LOW
    GPIO.cleanup()                      # at the end
"""
from signal import pause

from gpiozero import LED, Button

LED_PIN = 17
BUTTON_PIN = 2

led = LED(LED_PIN)
button = Button(BUTTON_PIN)
presses = 0


def pressed():
    global presses
    presses += 1
    led.on()
    print(f"pressed ({presses} times)")


def released():
    led.off()


button.when_pressed = pressed
button.when_released = released
# Other useful calls:
#   led.blink(on_time=2, n=1)     on for 2 s, once, without blocking
#   led.toggle()
#   button.wait_for_press()

print("Press the button (Ctrl+C to stop)")
try:
    pause()
except KeyboardInterrupt:
    print("\nStopped.")
