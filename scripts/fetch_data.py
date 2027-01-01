import datetime as dt

import pandas as pd
import requests
from common import LAT, LON

HF = "https://historical-forecast-api.open-meteo.com/v1/forecast"
AQ = "https://air-quality-api.open-meteo.com/v1/air-quality"
WEATHER_VARS = ["temperature_2m", "relative_humidity_2m", "precipitation",
                "precipitation_probability", "uv_index",
                "wind_speed_10m", "wind_direction_10m"]
AQ_VARS = ["us_aqi", "pm2_5", "pm10"]


def _get_chunk(url, variables, start, end):
    r = requests.get(
        url,
        params={"latitude": LAT, "longitude": LON,
                "hourly": ",".join(variables),
                "start_date": start.isoformat(), "end_date": end.isoformat(),
                "timezone": "UTC"},
        timeout=60,
    )
    r.raise_for_status()
    df = pd.DataFrame(r.json()["hourly"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    return df.set_index("time")


def _get_range(url, variables, start, end, chunk_days=90):
    frames, cur = [], start
    while cur <= end:
        chunk_end = min(cur + dt.timedelta(days=chunk_days - 1), end)
        frames.append(_get_chunk(url, variables, cur, chunk_end))
        cur = chunk_end + dt.timedelta(days=1)
    return pd.concat(frames)


def fetch_open_meteo(start, end):
    weather = _get_range(HF, WEATHER_VARS, start, end).add_prefix("om_")
    air = _get_range(AQ, AQ_VARS, start, end).add_prefix("om_")
    df = weather.join(air, how="outer")
    cutoff = pd.Timestamp.now(tz="UTC").floor("h")
    df = df[df.index < cutoff]                      # completed hours only
    df = df[~df.index.duplicated(keep="last")].sort_index()
    df["om_precipitation_probability"] = df["om_precipitation_probability"].astype("Int64")
    return df


if __name__ == "__main__":
    today = dt.datetime.now(dt.timezone.utc).date()
    df = fetch_open_meteo(today - dt.timedelta(days=3), today)
    print(df.shape)
    print(df.tail(3).T)
    print("nulls per column:\n", df.isna().sum())