import requests
from common import key

r = requests.get(
    "https://api.waqi.info/map/bounds/",
    params={"token": key("AQICN_API_KEY"), "latlng": "24.6,66.7,25.2,67.5"},
    timeout=15,
)
for s in r.json().get("data", []):
    print(s["station"]["name"], "|", s["station"]["time"], "| aqi:", s["aqi"])