import requests
from common import LAT, LON, save

r = requests.get(
    "https://air-quality-api.open-meteo.com/v1/air-quality",
    params={"latitude": LAT, "longitude": LON,
            "hourly": "pm2_5,pm10,us_aqi,european_aqi,uv_index",
            "timezone": "UTC", "past_days": 5, "forecast_days": 1},
    timeout=20,
)
print("status:", r.status_code)
body = r.json()
save("openmeteo_air", body)
if r.status_code == 200:
    print("units:", body["hourly_units"])
    print("us_aqi sample:", body["hourly"]["us_aqi"][:6])
else:
    print(body)