import datetime as dt

import requests
from common import LAT, LON

HF = "https://historical-forecast-api.open-meteo.com/v1/forecast"
VARS = ("temperature_2m", "uv_index", "precipitation_probability")
now = dt.datetime.now(dt.timezone.utc)
today = now.date()

r = requests.get(
    HF,
    params={"latitude": LAT, "longitude": LON, "hourly": ",".join(VARS),
            "start_date": (today - dt.timedelta(days=3)).isoformat(),
            "end_date": today.isoformat(), "timezone": "UTC"},
    timeout=30,
)
print("status:", r.status_code)
if r.status_code != 200:
    raise SystemExit(r.text[:300])

h = r.json()["hourly"]
print("now (UTC):", now.strftime("%Y-%m-%dT%H:%M"))
for var in VARS:
    last = max((t for t, v in zip(h["time"], h[var]) if v is not None), default=None)
    print(f"{var}: last non-null hour -> {last}")