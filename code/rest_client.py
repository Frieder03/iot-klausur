"""REST client with requests: get data from public web APIs (Session 9).

    python3 rest_client.py time Europe/Madrid      current time from timeapi.io
    python3 rest_client.py weather Madrid,ES       temperature from OpenWeatherMap
                                                   (export OWM_KEY=... first)
"""
import os
import sys

import requests


def get_time(zone="Europe/Madrid"):
    response = requests.get("https://timeapi.io/api/Time/current/zone",
                            params={"timeZone": zone}, timeout=10)
    if response.status_code != 200:
        raise SystemExit(f"Unknown time zone {zone!r} (HTTP {response.status_code})")
    data = response.json()       # dict: year, month, day, hour, minute, time, dayOfWeek ...
    print(f"The time in {zone} is: {data['time']} ({data['dayOfWeek']})")
    return data


def get_weather(city="Madrid,ES"):
    key = os.environ.get("OWM_KEY")
    if not key:
        raise SystemExit("Set the key first:  export OWM_KEY=...")
    response = requests.get("https://api.openweathermap.org/data/2.5/weather",
                            params={"q": city, "appid": key, "units": "metric"}, timeout=10)
    if response.status_code != 200:     # 401 wrong/new key, 404 unknown city
        raise SystemExit(f"HTTP {response.status_code}: {response.text[:200]}")
    data = response.json()
    print(f"{city}: {data['main']['temp']} ºC, humidity {data['main']['humidity']} %")
    return data


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "time"
    argument = sys.argv[2:]
    try:
        if what == "weather":
            get_weather(*argument)
        else:
            get_time(*argument)
    except requests.exceptions.RequestException as error:
        print(f"Network error: {error}")
