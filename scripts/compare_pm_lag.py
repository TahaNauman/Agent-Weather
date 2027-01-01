import time

import pandas as pd
import requests
from common import LAT, LON, key

DAYS = 14
now = int(time.time())

ow = requests.get(
    "https://api.openweathermap.org/data/2.5/air_pollution/history",
    params={"lat": LAT, "lon": LON, "start": now - DAYS * 86400, "end": now,
            "appid": key("OPEN_WEATHER_API_KEY")},
    timeout=30,
).json()["list"]
ow_df = pd.DataFrame(
    {"ow_pm25": [r["components"]["pm2_5"] for r in ow],
     "ow_pm10": [r["components"]["pm10"] for r in ow]},
    index=pd.to_datetime([r["dt"] for r in ow], unit="s", utc=True),
)

om = requests.get(
    "https://air-quality-api.open-meteo.com/v1/air-quality",
    params={"latitude": LAT, "longitude": LON, "hourly": "pm2_5,pm10",
            "timezone": "UTC", "past_days": DAYS, "forecast_days": 1},
    timeout=30,
).json()["hourly"]
om_df = pd.DataFrame(
    {"om_pm25": om["pm2_5"], "om_pm10": om["pm10"]},
    index=pd.to_datetime(om["time"], utc=True),
)

both = ow_df.join(om_df, how="inner")
print("overlapping hours:", len(both))
for p in ("pm25", "pm10"):
    print(p, "| mean OW:", round(both[f"ow_{p}"].mean(), 1),
          "| mean OM:", round(both[f"om_{p}"].mean(), 1))
    corrs = {lag: both[f"ow_{p}"].corr(both[f"om_{p}"].shift(lag))
             for lag in range(-12, 13)}
    best = max(corrs, key=corrs.get)
    print("   lag 0 corr:", round(corrs[0], 2),
          "| best lag:", best, "-> corr", round(corrs[best], 2))