import os
from pathlib import Path

def _load_env_fallback(env_path: Path):
    if not env_path.exists():
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip("'\"")
            os.environ.setdefault(key, val)

# Try python-dotenv first, fallback to standard library parser
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    _load_env_fallback(Path(__file__).resolve().parent / ".env")

def _parse_entity(val: str):
    val = str(val).strip()
    try:
        return int(val)
    except ValueError:
        return val

API_ID = int(os.environ.get("API_ID", 0))
API_HASH = os.environ.get("API_HASH", "")
SESSION_STRING = os.environ.get("SESSION_STRING", "")

SOURCE_CHAT = _parse_entity(os.environ.get("SOURCE_CHAT", ""))
TARGET_CHANNEL = _parse_entity(os.environ.get("TARGET_CHANNEL", ""))

_raw_keywords = os.environ.get("KEYWORDS", "")
KEYWORDS = [k.strip().lower() for k in _raw_keywords.split(",") if k.strip()]

MAX_TEXT_LEN = int(os.environ.get("MAX_TEXT_LEN", 60))
SEND_DELAY = float(os.environ.get("SEND_DELAY", 1.0))
