import requests
from common import key

headers = {"Authorization": f"Bearer {key('GROQ_API_KEY')}"}
base = "https://api.groq.com/openai/v1"

models = requests.get(f"{base}/models", headers=headers, timeout=20)
models.raise_for_status()
ids = [m["id"] for m in models.json()["data"]]
print("available:", ids)

# smoke test only: pick the first model that looks like a chat model
chat = next(i for i in ids if not any(x in i for x in ("whisper", "guard", "tts")))
r = requests.post(
    f"{base}/chat/completions",
    headers=headers,
    json={"model": chat,
          "messages": [{"role": "user", "content": "Reply with the word: ready"}]},
    timeout=30,
)
print("model:", chat, "| status:", r.status_code)
print(r.json()["choices"][0]["message"]["content"])