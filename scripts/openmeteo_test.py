import requests
from common import LAT, LON

WEATHER = ("temperature_2m,relative_humidity_2m,precipitation,"
           "precipitation_probability,uv_index,wind_speed_10m,wind_direction_10m")
HF = "https://historical-forecast-api.open-meteo.com/v1/forecast"
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"


def fetch(url, variables, start, end):
    r = requests.get(
        url,
        params={"latitude": LAT, "longitude": LON, "hourly": variables,
                "start_date": start, "end_date": end, "timezone": "UTC"},
        timeout=30,
    )
    if r.status_code != 200:
        print("  status", r.status_code, r.text[:150])
        return None
    return r.json()["hourly"]


print("== How far back does historical-forecast go? ==")
for year in (2025, 2024, 2023, 2022, 2021, 2020):
    h = fetch(HF, WEATHER, f"{year}-11-01", f"{year}-11-03")
    if h:
        print(year, {v: sum(x is not None for x in h[v]) for v in WEATHER.split(",")})

print("== Archive vs historical-forecast, same 3 days ==")
cols = "temperature_2m,relative_humidity_2m,wind_speed_10m"
a = fetch(ARCHIVE, cols, "2025-11-01", "2025-11-03")
f = fetch(HF, cols, "2025-11-01", "2025-11-03")
if a and f:
    for v in cols.split(","):
        diffs = [abs(x - y) for x, y in zip(a[v], f[v])
                 if x is not None and y is not None]
        print(v, "mean abs diff:", round(sum(diffs) / len(diffs), 2))