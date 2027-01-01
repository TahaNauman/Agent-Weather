import requests
from common import LAT, LON, key, save

token = key("AQICN_API_KEY")
for name, url in {
    "city": f"https://api.waqi.info/feed/karachi/?token={token}",
    "geo": f"https://api.waqi.info/feed/geo:{LAT};{LON}/?token={token}",
}.items():
    body = requests.get(url, timeout=15).json()
    save(f"aqicn_{name}", body)
    if body.get("status") != "ok":
        print(name, "ERROR:", body)
        continue
    d = body["data"]
    print(name, "| aqi:", d["aqi"], "| station:", d["city"]["name"],
          "| time:", d["time"]["s"], "| dominant:", d.get("dominentpol"))
    print("   pollutants/weather keys:", list(d["iaqi"].keys()))