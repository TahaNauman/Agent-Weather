import os

import hopsworks
import requests
from common import LAT, LON, key

REQUIRED = ["OPEN_WEATHER_API_KEY", "HOPSWORKS_API_KEY"]

for name in REQUIRED:
    print(name, "set" if os.getenv(name) else "MISSING")
missing = [n for n in REQUIRED if not os.getenv(n)]
if missing:
    raise SystemExit(f"Missing required secrets: {missing}")

r = requests.get(
    "https://api.open-meteo.com/v1/forecast",
    params={"latitude": LAT, "longitude": LON, "hourly": "temperature_2m",
            "past_days": 1, "forecast_days": 1, "timezone": "UTC"},
    timeout=30,
)
r.raise_for_status()
print("open-meteo rows:", len(r.json()["hourly"]["time"]))

r = requests.get(
    "https://api.openweathermap.org/data/2.5/weather",
    params={"lat": LAT, "lon": LON, "units": "metric",
            "appid": key("OPEN_WEATHER_API_KEY")},
    timeout=30,
)
r.raise_for_status()
print("openweather status:", r.status_code)

project = hopsworks.login(api_key_value=key("HOPSWORKS_API_KEY"))
print("hopsworks project:", project.name)
print("feature store:", project.get_feature_store().name)