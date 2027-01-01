import json

import pandas as pd
import requests
from common import LAT, LON, SAMPLES

ow = json.loads((SAMPLES / "openweather_air_history.json").read_text(encoding="utf-8"))
ow_df = pd.DataFrame(
    {"ow_pm25": [r["components"]["pm2_5"] for r in ow["list"]],
     "ow_pm10": [r["components"]["pm10"] for r in ow["list"]]},
    index=pd.to_datetime([r["dt"] for r in ow["list"]], unit="s", utc=True),
)

om = requests.get(
    "https://air-quality-api.open-meteo.com/v1/air-quality",
    params={"latitude": LAT, "longitude": LON, "hourly": "pm2_5,pm10",
            "timezone": "UTC", "past_days": 3, "forecast_days": 1},
    timeout=30,
).json()["hourly"]
om_df = pd.DataFrame(
    {"om_pm25": om["pm2_5"], "om_pm10": om["pm10"]},
    index=pd.to_datetime(om["time"], utc=True),
)

both = ow_df.join(om_df, how="inner")
print("overlapping hours:", len(both))
for p in ("pm25", "pm10"):
    diff = both[f"ow_{p}"] - both[f"om_{p}"]
    print(p, "| mean diff (OW - OM):", round(diff.mean(), 1),
          "| mean abs diff:", round(diff.abs().mean(), 1),
          "| correlation:", round(both[f"ow_{p}"].corr(both[f"om_{p}"]), 2))