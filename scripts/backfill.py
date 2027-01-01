import datetime as dt
import pandas as pd

import hopsworks
from common import key
from fetch_data import fetch_open_meteo

START = dt.date(2024, 5, 1)

project = hopsworks.login(api_key_value=key("HOPSWORKS_API_KEY"))
fs = project.get_feature_store()
fg = fs.get_feature_group("raw_observations", version=2)

today = dt.datetime.now(dt.timezone.utc).date()
df = fetch_open_meteo(START, today).rename_axis("ts_utc").reset_index()
print("rows:", len(df), "| first:", df["ts_utc"].min(), "| last:", df["ts_utc"].max())
print("nulls per column:\n", df.isna().sum())

nulls = df.loc[df["om_precipitation_probability"].isna(), "ts_utc"]
runs = (nulls.diff() != pd.Timedelta(hours=1)).cumsum()
print("rain-probability gaps:")
for _, g in nulls.groupby(runs):
    print("  ", g.iloc[0], "->", g.iloc[-1], f"({len(g)} h)")
    
fg.insert(df, write_options={"wait_for_job": True})
print("rows in feature group:", len(fg.read()))