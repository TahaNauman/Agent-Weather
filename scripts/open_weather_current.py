import requests
from common import LAT, LON, key, save

r = requests.get(
    "https://api.openweathermap.org/data/2.5/weather",
    params={"lat": LAT, "lon": LON, "units": "metric",
            "appid": key("OPEN_WEATHER_API_KEY")},
    timeout=15,
)
print("status:", r.status_code)  # 401 = key not active yet
r.raise_for_status()
data = r.json()
save("openweather_current", data)
print("main:", data["main"])
print("wind:", data["wind"])
print("rain:", data.get("rain"))  # often missing when it isn't raining
print("timestamp (unix, UTC):", data["dt"])