import time

import requests
from common import LAT, LON, key, save

base = "https://api.openweathermap.org/data/2.5/air_pollution"
auth = {"lat": LAT, "lon": LON, "appid": key("OPEN_WEATHER_API_KEY")}

cur = requests.get(base, params=auth, timeout=15)
cur.raise_for_status()
save("openweather_air_current", cur.json())
print(cur.json()["list"][0])

now = int(time.time())
hist = requests.get(
    base + "/history",
    params={**auth, "start": now - 48 * 3600, "end": now},
    timeout=15,
)
hist.raise_for_status()
save("openweather_air_history", hist.json())
print("history rows:", len(hist.json()["list"]))