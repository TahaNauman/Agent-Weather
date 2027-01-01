import datetime as dt

import requests
from common import LAT, LON

VARS = "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,uv_index"
today = dt.date.today()
start = (today - dt.timedelta(days=4)).isoformat()
end = (today - dt.timedelta(days=2)).isoformat()
base = {"latitude": LAT, "longitude": LON, "hourly": VARS, "timezone": "UTC"}

live = requests.get(
    "https://api.open-meteo.com/v1/forecast",
    params={**base, "past_days": 5, "forecast_days": 1}, timeout=30,
).json()["hourly"]
hist = requests.get(
    "https://historical-forecast-api.open-meteo.com/v1/forecast",
    params={**base, "start_date": start, "end_date": end}, timeout=30,
).json()["hourly"]

index = {t: i for i, t in enumerate(live["time"])}
for v in VARS.split(","):
    diffs = []
    for i, t in enumerate(hist["time"]):
        j = index.get(t)
        if j is None:
            continue
        a, b = hist[v][i], live[v][j]
        if a is not None and b is not None:
            diffs.append(abs(a - b))
    avg = round(sum(diffs) / len(diffs), 3) if diffs else "no data"
    print(v, "| n =", len(diffs), "| mean abs diff:", avg)