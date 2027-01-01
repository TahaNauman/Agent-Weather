import json
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # finds .env by walking up from this file's folder

LAT, LON = 24.8607, 67.0011  # Karachi
SAMPLES = Path(__file__).resolve().parent.parent / "samples"
SAMPLES.mkdir(exist_ok=True)


def key(name):
    value = os.getenv(name)
    if not value:
        raise SystemExit(f"Missing {name} in .env")
    return value


def save(name, data):
    path = SAMPLES / f"{name}.json"
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"saved -> {path}")