# Übungsklausur (Prognose, im Stil von Dez. 2019 / Dez. 2021)

Zeit: 1 h (echte Klausur) · Notizen und Internet erlaubt, keine KI · max. 10 Punkte.
Erst selbst versuchen, dann unten in den Lösungshinweisen nachschauen.

---

### Exercise 1: JSON (1 point)

Write a program in Python that displays a JSON on the screen every 2 seconds with this format:
`{"timestamp": unix time, "id": "your ID", "temperature": ..., "humidity": ..., "pressure": ...}`
(values from the Sense HAT, rounded to one decimal).

*Now choose three of the following four exercises:*

### Exercise 2: Sensors (3 points)

Show the temperature on the LED matrix. The colour of the text must be blue below 18 ºC,
green between 18 and 26 ºC and red above 26 ºC. Pressing the joystick (middle) switches
between temperature and humidity.

### Exercise 3: MQTT (3 points)

A) Publish the JSON from exercise 1 every 5 s to `ETSIDI/<ID>/station`. When the humidity
is above 60 %, also publish `"ALARM"` to `ETSIDI/<ID>/alarm`.

B) A second program subscribes to both topics, shows the values formatted
("The temperature is: 23.9 ºC") and, for every alarm, lights the LED matrix red for 3 s.
It must not crash if an invalid JSON arrives.

### Exercise 4: ThingSpeak (3 points)

Upload temperature and humidity to your ThingSpeak channel every 20 s (field1, field2).
Write a second program that reads the last 5 entries and prints the average temperature.

### Exercise 5: API REST with Flask (3 points)

A) `GET /pressure` returns the pressure as JSON.

B) `POST /pixel` with the parameters `x`, `y` (0–7) and `colour` (`red`, `green`, `blue`)
lights one pixel of the LED matrix. Wrong parameters must return status 400.

---

## Lösungshinweise (welche Vorlage, was ändern)

**Ex. 1** – [`json_message.py`](code/json_message.py): in `build_message()` die Felder ersetzen
(`"timestamp": int(time.time())`, `"id": config.MY_ID`, `get_humidity()`, `get_pressure()`),
`time.sleep(2)`.

**Ex. 2** – [`sensor_values.py`](code/sensor_values.py) mit `MODE = "text"`: dort wird schon per
Joystick umgeschaltet; `text_colour=colour_for(values["temperature"])` statt fest `RED` einsetzen.

**Ex. 3** – A) [`mqtt_publisher.py`](code/mqtt_publisher.py): `TOPIC` auf `.../station`,
`PERIOD_S = 5`, nach dem Senden:
```python
if message["humidity"] > 60:
    client.publish(f"{config.TOPIC}/alarm", "ALARM", qos=1)
```
B) [`mqtt_subscriber.py`](code/mqtt_subscriber.py): am Anfang von `on_message`:
```python
if message.topic.endswith("/alarm"):
    leds_on_for(3, RED)
    return
```
und bei `/data` → `/station` prüfen; Ausgabe:
```python
print(f"The temperature is: {data['temperature']} ºC")
```

**Ex. 4** – [`thingspeak_upload.py`](code/thingspeak_upload.py): `PERIOD_S = 20`,
`"field2": message["humidity"]`. Lesen: `python3 thingspeak_read.py --stats 5`.

**Ex. 5** – [`flask_api.py`](code/flask_api.py): `get_sensors` kopieren → `/pressure`;
`set_matrix` kopieren:
```python
@app.post("/pixel")
def set_pixel():
    try:
        x, y = int(param("x")), int(param("y"))
    except (TypeError, ValueError):
        return error("x and y must be numbers")
    colour = str(param("colour") or "").lower()
    if not (0 <= x <= 7 and 0 <= y <= 7) or colour not in ("red", "green", "blue"):
        return error("x, y: 0-7, colour: red, green or blue")
    sense.set_pixel(x, y, COLOURS[colour])
    return jsonify({"x": x, "y": y, "colour": colour}), 200
```
Test: `curl -X POST -d "x=3&y=4&colour=red" http://localhost:8080/pixel`
