import requests
from common import LAT, LON, key

HF = "https://historical-forecast-api.open-meteo.com/v1/forecast"
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"


def hourly(url, variables, start, end):
    r = requests.get(
        url,
        params={"latitude": LAT, "longitude": LON, "hourly": variables,
                "start_date": start, "end_date": end, "timezone": "UTC"},
        timeout=30,
    )
    if r.status_code != 200:
        print("  status", r.status_code, r.text[:120])
        return None
    return r.json()["hourly"]


print("== 1. AQICN bounding box, with a control ==")
token = key("AQICN_API_KEY")
boxes = {"Karachi": "24.6,66.7,25.2,67.5",
         "Ahmedabad (control)": "22.9,72.3,23.2,72.8"}
for name, box in boxes.items():
    r = requests.get("https://api.waqi.info/map/bounds/",
                     params={"token": token, "latlng": box}, timeout=15)
    body = r.json()
    data = body.get("data")
    print(name, "| http", r.status_code, "| status", body.get("status"),
          "| stations:", len(data) if isinstance(data, list) else data)

print("== 2. When does rain probability start? ==")
months = [(2023, 11), (2023, 12)] + [(2024, m) for m in range(1, 12)]
for y, m in months:
    h = hourly(HF, "precipitation_probability", f"{y}-{m:02d}-01", f"{y}-{m:02d}-02")
    if h:
        n = sum(x is not None for x in h["precipitation_probability"])
        print(f"{y}-{m:02d}: {n}/{len(h['precipitation_probability'])}")

print("== 3. Archive vs historical forecast, older periods ==")
cols = "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m"
for start, end in [("2023-11-01", "2023-11-03"), ("2024-07-20", "2024-07-22")]:
    a, f = hourly(ARCHIVE, cols, start, end), hourly(HF, cols, start, end)
    if a and f:
        print(start)
        for v in cols.split(","):
            d = [abs(x - y) for x, y in zip(a[v], f[v])
                 if x is not None and y is not None]
            print("  ", v, "mean abs diff:", round(sum(d) / len(d), 2) if d else "no data")