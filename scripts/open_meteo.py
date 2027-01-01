import datetime as dt

import requests
from common import LAT, LON, save

HOURLY = ("temperature_2m,relative_humidity_2m,precipitation,"
          "precipitation_probability,uv_index,wind_speed_10m,wind_direction_10m")

f = requests.get(
    "https://api.open-meteo.com/v1/forecast",
    params={"latitude": LAT, "longitude": LON, "hourly": HOURLY,
            "timezone": "UTC", "past_days": 2, "forecast_days": 2},
    timeout=20,
)
print("forecast status:", f.status_code)
save("openmeteo_forecast", f.json())
print("forecast units:", f.json().get("hourly_units"))

end = dt.date.today() - dt.timedelta(days=7)  # archive lags a few days
start = end - dt.timedelta(days=3)
a = requests.get(
    "https://archive-api.open-meteo.com/v1/archive",
    params={"latitude": LAT, "longitude": LON, "hourly": HOURLY,
            "start_date": start.isoformat(), "end_date": end.isoformat(),
            "timezone": "UTC"},
    timeout=20,
)
print("archive status:", a.status_code)
save("openmeteo_archive", a.json())
if a.status_code != 200:
    print("archive says:", a.json())  # tells you which variable it rejects
else:
    h = a.json()["hourly"]
    for var in HOURLY.split(","):
        vals = h.get(var, [])
        print(f"{var}: {len(vals)} rows, nulls: {sum(v is None for v in vals)}")