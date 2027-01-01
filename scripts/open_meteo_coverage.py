import requests
from common import LAT, LON


def coverage(url, variables, start, end):
    r = requests.get(
        url,
        params={"latitude": LAT, "longitude": LON, "hourly": variables,
                "start_date": start, "end_date": end, "timezone": "UTC"},
        timeout=30,
    )
    if r.status_code != 200:
        print("  status", r.status_code, r.text[:200])
        return
    h = r.json()["hourly"]
    for var in variables.split(","):
        vals = h[var]
        print(f"  {var}: {sum(v is not None for v in vals)}/{len(vals)} non-null")


AQ = "https://air-quality-api.open-meteo.com/v1/air-quality"
for year in (2025, 2024, 2023, 2022):
    print("air quality", year)
    coverage(AQ, "pm2_5,pm10,us_aqi,uv_index", f"{year}-11-01", f"{year}-11-03")

# I'm not certain this endpoint exists; the output will tell us.
HF = "https://historical-forecast-api.open-meteo.com/v1/forecast"
print("historical forecast")
coverage(HF, "uv_index,precipitation_probability", "2025-11-01", "2025-11-03")