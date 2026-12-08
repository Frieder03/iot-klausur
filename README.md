# IoT-Klausur – Vorlagen für den Raspberry Pi

Vorbereitung für die Klausur *Practical IoT with Raspberry Pi* (UPM, ETSIDI).
Klausur: **10.12., 12:00 – 1 Stunde, einzeln am Pi. Notizen und Internet erlaubt, kein Chat / keine KI.**
„You must know how to set it up and use it“ → Abschnitt 0 (Pi einrichten) sicher können.

### Zeitplan für 60 Minuten
| Minute | |
|---|---|
| 0–8 | Pi läuft, Netzwerk, SSH, Repo klonen, `setup_pi.sh`, Sense-HAT-Test |
| 8–15 | Pflichtaufgabe (JSON) – Vorlage anpassen, laufen lassen, abgeben |
| 15–55 | Wahlaufgaben, je ~13 min. **Erst die sicheren** (MQTT, Flask), dann der Rest |
| 55–60 | Alle Dateien gespeichert und benannt? Programme einmal laufen lassen |

Hängst du an einer Aufgabe länger als 15 min fest: weiter zur nächsten, Teilpunkte mitnehmen.

---

## 0. Den Pi einrichten (das wird geprüft)

**SD-Karte vorbereiten** (falls nötig) mit dem *Raspberry Pi Imager*:
Gerät wählen → *Raspberry Pi OS* → SD-Karte → **„Einstellungen bearbeiten“**: Hostname
(`raspberrypi`), Benutzer + Passwort, WLAN (SSID, Passwort, Land `ES`), Reiter *Dienste*:
**SSH aktivieren**. Schreiben, Karte in den Pi, Strom an (erster Start dauert ~1–2 min).

**Verbinden**
```bash
ping raspberrypi.local          # vom Laptop: antwortet der Pi? (Laptop im selben Netz!)
ssh pi@raspberrypi.local        # oder ssh <user>@<ip>
hostname -I                     # auf dem Pi: eigene IP (mit Monitor + Tastatur)
sudo nmtui                      # auf dem Pi: WLAN auswählen (Menü)
nmcli dev wifi connect "SSID" password "PASSWORT"    # dasselbe als Befehl
```

**Schnittstellen und Pakete**
```bash
sudo raspi-config               # Interface Options → I2C an (Sense HAT), SSH, VNC, SPI
sudo apt update
sudo apt install -y git sense-hat mosquitto mosquitto-clients python3-venv
```

**Testen**
```bash
python3 -c "from sense_hat import SenseHat; s=SenseHat(); print(s.get_temperature()); s.show_message('OK')"
i2cdetect -y 1                  # Sense HAT erkannt? (Adressen wie 1c, 39, 5c, 5f, 6a)
pinout                          # GPIO-Belegung anzeigen
```

**Python-Pakete:** `pip install` direkt gibt auf neuem Raspberry Pi OS den Fehler
`externally-managed-environment` → **venv** verwenden (macht `setup_pi.sh`):
```bash
python3 -m venv --system-site-packages .venv   # sieht trotzdem sense_hat aus apt
source .venv/bin/activate
pip install paho-mqtt flask requests
```

**Eigener MQTT-Broker auf dem Pi** (wenn der öffentliche nicht geht):
```bash
sudo systemctl enable --now mosquitto           # starten + bei jedem Boot
# Mosquitto 2 hört nur auf localhost. Für andere Geräte (Laptop) freigeben:
echo -e "listener 1883\nallow_anonymous true" | sudo tee /etc/mosquitto/conf.d/local.conf
sudo systemctl restart mosquitto
```

**Sonstiges:** `sudo reboot`, `sudo shutdown -h now` (vor Strom aus!), `ls`, `cd`, `nano datei.py`,
`python3 datei.py`, Strg+C beendet ein Programm, `scp datei.py pi@raspberrypi.local:~/` kopiert eine Datei.

Alle Programme sind getestet: auf dem Pi mit Sense HAT, auf dem Laptop ohne
(dort simuliert [`fake_sense_hat.py`](code/fake_sense_hat.py) die Werte und gibt die LEDs als Text aus).

---

## 1. In der Klausur: dieses Repo auf den Pi holen

```bash
ssh pi@<ip-des-pi>                       # Laborstandard: pi / raspberry
git clone https://github.com/Frieder03/iot-klausur.git
cd iot-klausur
bash setup_pi.sh                         # installiert paho-mqtt, flask, requests
source .venv/bin/activate                # in JEDEM neuen Terminal wieder ausführen
cd code
python3 json_message.py                  # Test: gibt jede Sekunde ein JSON aus
```

War das Repo schon geklont: `cd iot-klausur && git pull`.
Mehrere Terminals über SSH: einfach zweimal `ssh` öffnen, oder `tmux` (Strg+B, dann C = neues Fenster, Strg+B, dann N = wechseln).
Dateien bearbeiten: `nano datei.py` (Strg+O speichern, Strg+X beenden), oder VS Code mit „Remote-SSH“.

---

## 2. So sieht die Klausur aus

| | Dez. 2019 | Dez. 2021 |
|---|---|---|
| Pflicht | – | **JSON** (1 P.): Zeit, Stadt, Temperatur jede Sekunde ausgeben |
| Sensoren | – | **Taupunkt** auf dem Sense HAT, Text blinkt bei Kondensation (3 P.) |
| MQTT | JSON (Name + Float) senden/empfangen (2,5 P.), **LED 2 s** pro Nachricht (1,5 P.) | JSON nur senden, wenn **T < 12 °C**, zweites Programm zeigt es an (3 P.) |
| Cloud (REST-Client) | alle 5 s JSON zu **Altair** hochladen, dann echte Temperatur + Datum (3 P.) | alle 5 s JSON zu **ThingSpeak**, letzten Eintrag lesen (3 P.) |
| Flask (REST-Server) | **GET** Beschleunigungssensor im Browser (3 P.) | **POST** Rotation der LED-Matrix (0/90/180/270) + Testnachricht (3 P.) |

(Beide Altklausuren hatten 1:30 h – diesmal ist es **1 h**, also vermutlich weniger oder kürzere Aufgaben.)

**Muster:** immer dieselben 4–5 Themen, 2021 war das Format „1 Pflichtaufgabe + 3 von 4 wählen“.
Immer mit dem **Sense HAT**, immer **JSON**, Topic wie `ETSIDI/ID`, beliebiger Broker.
Die Aufgaben bauen aufeinander auf: das JSON aus Aufgabe 1 wird per MQTT oder an ThingSpeak geschickt.

### Prognose für diese Klausur

Sehr wahrscheinlich (war in jedem Jahr dabei):
- **JSON** mit Sense-HAT-Werten + Zeit erzeugen und ausgeben
- **MQTT** Publisher + Subscriber mit JSON, mit einer kleinen Zusatzbedingung
  (Schwellwert, LED bei Nachricht, Farbe je nach Temperatur, Befehl schaltet LEDs)
- **ThingSpeak**: hochladen (POST) und lesen (GET) – dieses Jahr in Session 9 behandelt
- **Flask**: ein GET, das einen Sensor liefert, oder ein POST, das etwas am Sense HAT ändert

Möglich (aus den Übungen dieses Jahres):
- Sensor-Rechnung + LED-Anzeige (Taupunkt, Farbe je Temperatur, Joystick, Wasserwaage)
- MQTT-Zusatzübungen B–E aus Session 8: LED per Befehl, Joystick-Tür, Retained/Last Will, Wetterstation
- Threads mit Lock (Session 7), timeapi.io / OpenWeatherMap abfragen (Session 9)

Eine Übungsklausur in diesem Stil steht in [`probeklausur.md`](probeklausur.md).

---

## 3. Welche Datei für welche Aufgabe – und was du änderst

Alle Programme liegen in [`code/`](code/). Gemeinsame Einstellungen (Topic, Broker, Stadt, Port) stehen in [`config.py`](code/config.py).

| Aufgabe | Datei | Was du in der Klausur anpasst |
|---|---|---|
| JSON jede Sekunde | [`json_message.py`](code/json_message.py) | Felder in `build_message()` (z. B. `"name": "temp0", "value": ...`), `CITY` in config.py |
| MQTT senden | [`mqtt_publisher.py`](code/mqtt_publisher.py) | `SEND_ONLY_BELOW = 12`, `PERIOD_S` |
| MQTT empfangen | [`mqtt_subscriber.py`](code/mqtt_subscriber.py) | `LED_SECONDS = 2` (LED pro Nachricht), `COLOUR_BY_TEMPERATURE = True` |
| MQTT-Befehl → LEDs | [`mqtt_led_command.py`](code/mqtt_led_command.py) | Befehle / Farben in `COLOURS` |
| Sensor + Anzeige | [`sensor_dew_point.py`](code/sensor_dew_point.py), [`sensor_values.py`](code/sensor_values.py) | Formel, `MODE` (`"colour"`, `"text"`, `"level"`) |
| ThingSpeak hochladen | [`thingspeak_upload.py`](code/thingspeak_upload.py) | Felder in `upload()`, `PERIOD_S` |
| ThingSpeak lesen | [`thingspeak_read.py`](code/thingspeak_read.py) | `--led` (auf der Matrix zeigen), `--stats 10` |
| Flask GET/POST | [`flask_api.py`](code/flask_api.py) | neue Route kopieren: `@app.get(...)` oder `@app.post(...)` |
| Web-API abfragen | [`rest_client.py`](code/rest_client.py) | URL und Parameter |
| Threads + Lock | [`threads_lock.py`](code/threads_lock.py) | Perioden, Grenzwerte |
| GPIO-LED/Taster | [`gpio_led_button.py`](code/gpio_led_button.py) | Pin-Nummern |

**Wie viel Code?** Meist 1–5 Zeilen pro Aufgabe ändern. Neue Varianten entstehen durch
**Kopieren eines Musters**: eine neue Flask-Route ist ein Copy-Paste von `set_rotation`, eine neue
MQTT-Reaktion ist ein `if` in `on_message`, eine neue Sensorformel eine Zeile in der Schleife.
Reconnect, Fehlerbehandlung und paho-1.x/2.x-Kompatibilität sind schon fertig.

**Abgabe:** Pro Aufgabe eine eigene Datei mit dem Namen der Aufgabe abgeben
(z. B. `cp mqtt_publisher.py ex3_publisher.py`), damit der Prüfer sie findet.

---

## 4. Testen in der Klausur

```bash
# MQTT: alles mitlesen, was unter deinem Topic ankommt
mosquitto_sub -h test.mosquitto.org -t "ETSIDI/friederbunne/#" -v
# MQTT: eine Nachricht von Hand senden
mosquitto_pub -h test.mosquitto.org -t ETSIDI/friederbunne/led/set -m ON

# Flask: GET im Browser des Laptops:  http://<ip-des-pi>:8080/accelerometer
hostname -I                                   # IP des Pi
curl http://localhost:8080/sensors
curl -X POST -H "Content-Type: application/json" -d '{"angle": 90}' http://localhost:8080/rotation
curl -X POST -d "angle=90" http://localhost:8080/rotation       # als Formular, geht auch

# Anderer Broker, ohne Code zu ändern:
MQTT_BROKER=broker.hivemq.com python3 mqtt_publisher.py

# ThingSpeak-Keys nur im Terminal setzen, NIE ins Repo schreiben:
export TS_CHANNEL=1234567 TS_WRITE_KEY=XXXX TS_READ_KEY=XXXX
```

Auf dem Laptop ohne Sense HAT Werte erzwingen: `FAKE_TEMP=10 python3 mqtt_publisher.py`.

---

## 5. Fallen (hier verliert man Punkte)

- **Sense-HAT-Temperatur ist ~30 °C**, weil die CPU heizt. „Unter 12 °C“ passiert in der Klausur nie →
  zum Vorführen den Grenzwert kurz hochsetzen (z. B. 40) und das als Kommentar dazuschreiben.
- **ThingSpeak nimmt nur 1 Update pro 15 s an.** Verlangt die Aufgabe 5 s, wird jede zweite/dritte
  Anfrage mit `0` beantwortet (HTTP 200, aber nicht gespeichert). Im Code kommentieren.
- ThingSpeak liefert alle Werte als **Strings** → `float(entry["field1"])`.
- **Taupunkt-Formel:** T − Taupunkt = (100 − RH)/5, also wird der Taupunkt nur bei RH = 100 % erreicht →
  anhauchen oder `python3 sensor_dew_point.py --test`.
- MQTT-Payload kommt als **bytes** → `message.payload.decode("utf-8")`, dann `json.loads(...)`.
- `subscribe()` gehört in **`on_connect`** (sonst nach Reconnect weg).
- Ohne `loop_start()` / `loop_forever()` passiert bei MQTT nichts.
- Flask muss mit `host="0.0.0.0"` laufen, sonst nicht vom Laptop erreichbar.
- Port 5000 ist auf dem Mac belegt (AirPlay) → wir nutzen **8080**.
- `test.mosquitto.org` hängt manchmal → `broker.hivemq.com` oder `sudo systemctl start mosquitto` + `localhost`.
- paho-mqtt 1.x (apt) vs 2.x (pip): [`mqtt_client.py`](code/mqtt_client.py) kann beides.
- Sehr alte Flask-Version (< 2.0, Fehler `'Flask' object has no attribute 'get'`):
  `@app.route("/x", methods=["POST"])` statt `@app.post("/x")` schreiben – oder `.venv` aktivieren.

---

## 6. Spickzettel

### Sense HAT
```python
from sense_hat import SenseHat
sense = SenseHat()
sense.get_temperature()        # ºC          sense.get_humidity()   # %
sense.get_pressure()           # mbar (hPa)  sense.get_compass()    # Grad
sense.get_accelerometer_raw()  # {"x","y","z"} in g   (flach: z ≈ 1)
sense.get_orientation()        # {"pitch","roll","yaw"} in Grad
sense.show_message("Hi", scroll_speed=0.1, text_colour=(255,0,0), back_colour=(0,0,0))
sense.show_letter("A")         sense.clear()        sense.clear((0,255,0))
sense.set_pixel(x, y, (r,g,b)) sense.set_rotation(90)   # 0/90/180/270
for e in sense.stick.get_events():          # Joystick ohne Blockieren
    if e.action == "pressed" and e.direction == "middle": ...
```

### JSON und Zeit
```python
import json, time
from datetime import datetime
text = json.dumps({"t": 21.5})      # dict -> String
data = json.loads(text)             # String -> dict
datetime.now().strftime("%Y-%m-%d %H:%M:%S")
time.time()                                            # Unix-Timestamp
datetime.fromtimestamp(ts).strftime("%H:%M:%S")        # Timestamp -> lesbar
```

### MQTT (paho)
```python
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
def on_connect(client, userdata, flags, reason_code, properties): client.subscribe(TOPIC)
def on_message(client, userdata, msg): data = json.loads(msg.payload.decode("utf-8"))
client.on_connect = on_connect; client.on_message = on_message
client.will_set(TOPIC + "/status", "offline", qos=1, retain=True)   # Last Will
client.connect(BROKER, 1883, 60)
client.loop_start()   # Hintergrund (Publisher)  |  client.loop_forever()  # blockiert (Subscriber)
client.publish(TOPIC, json.dumps(data), qos=1, retain=False)
```
QoS 0 = höchstens einmal, 1 = mindestens einmal, 2 = genau einmal.
Wildcards: `+` = genau eine Ebene, `#` = beliebig viele (nur am Ende).
Retained: Broker speichert die letzte Nachricht für neue Abonnenten.

### REST-Client (requests)
```python
r = requests.post("https://api.thingspeak.com/update", data={"api_key": KEY, "field1": 22}, timeout=10)
r = requests.get(f"https://api.thingspeak.com/channels/{ID}/feeds/last.json", params={"api_key": RKEY})
r.status_code, r.text, r.json()
```
Methoden: GET lesen, POST erstellen/senden, PUT ändern, DELETE löschen.
Codes: 200 OK, 201 erstellt, 400 falsche Parameter, 401/403 Key, 404 nicht gefunden, 429 zu viele Anfragen, 500 Serverfehler.

### Flask (REST-Server)
```python
from flask import Flask, jsonify, request
app = Flask(__name__)

@app.get("/temperature")
def temperature():
    return jsonify({"temperature": sense.get_temperature()})

@app.post("/rotation")
def rotation():
    angle = int(request.get_json(silent=True)["angle"])   # JSON-Body
    # request.form["angle"]  Formular,   request.args["angle"]  ?angle=90
    ...
    return jsonify({"angle": angle}), 200

app.run(host="0.0.0.0", port=8080)
```
