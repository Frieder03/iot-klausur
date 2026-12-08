"""Threads and a lock (Session 7).

Thread "monitor": reads the temperature every 10 s and writes the global variable.
Thread "action":  reads the global variable every 60 s and switches the LEDs:
                  < 22 ºC red (heating), > 28 ºC green (air conditioning), else off.
The lock makes sure only one thread uses the variable at the same time.

Run:  python3 threads_lock.py          (Ctrl+C to stop)
"""
import threading
import time

try:
    from sense_hat import SenseHat
except ImportError:
    from fake_sense_hat import SenseHat

MONITOR_PERIOD_S = 10
ACTION_PERIOD_S = 60
RED, GREEN = (255, 0, 0), (0, 255, 0)

sense = SenseHat()
temperature = None                  # shared global variable
lock = threading.Lock()
stop = threading.Event()            # set() ends both threads


def monitor():
    global temperature
    while not stop.is_set():
        value = round(sense.get_temperature(), 1)
        with lock:
            temperature = value
        print(f"[monitor] temperature {value} ºC")
        stop.wait(MONITOR_PERIOD_S)            # like sleep, but ends at once on stop


def action():
    stop.wait(1)                    # give the monitor time for its first reading
    while not stop.is_set():
        with lock:
            value = temperature
        if value is not None:
            if value < 22:
                sense.clear(RED)
                print(f"[action] {value} ºC -> heating (red)")
            elif value > 28:
                sense.clear(GREEN)
                print(f"[action] {value} ºC -> air conditioning (green)")
            else:
                sense.clear()
                print(f"[action] {value} ºC -> nothing")
        stop.wait(ACTION_PERIOD_S)


threads = [threading.Thread(target=monitor, name="monitor"),
           threading.Thread(target=action, name="action")]
for thread in threads:
    thread.start()

try:
    while True:
        time.sleep(0.5)
except KeyboardInterrupt:
    print("\nStopping ...")
    stop.set()
    for thread in threads:
        thread.join()
    sense.clear()
