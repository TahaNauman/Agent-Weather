import datetime as dt

import hopsworks
from common import key
from fetch_data import fetch_open_meteo

project = hopsworks.login(api_key_value=key("HOPSWORKS_API_KEY"))
fs = project.get_feature_store()

fg = fs.get_or_create_feature_group(
    name="raw_observations",
    version=2,
    primary_key=["ts_utc"],
    event_time="ts_utc",
    stream=True,
    description="Hourly Open-Meteo weather and air quality for Karachi (UTC)",
)
today = dt.datetime.now(dt.timezone.utc).date()
df = fetch_open_meteo(today - dt.timedelta(days=3), today)
df = df.rename_axis("ts_utc").reset_index()
print("rows to write:", len(df))

fg.insert(df, write_options={"wait_for_job": True})

back = fg.read()
print("rows in feature group:", len(back))