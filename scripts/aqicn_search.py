import requests
from common import key, save

r = requests.get(
    "https://api.waqi.info/search/",
    params={"token": key("AQICN_API_KEY"), "keyword": "karachi"},
    timeout=15,
)
body = r.json()
save("aqicn_search_karachi", body)
print(body.get("status"))
for s in body.get("data", []):
    print(s["station"]["name"], "|", s["time"]["stime"], "| aqi:", s["aqi"])