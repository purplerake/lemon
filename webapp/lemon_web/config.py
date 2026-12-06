"""App-scoped settings: no parent-project discovery or baseline environment aliases."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / '.env')


def get_api_key():
    return os.environ.get("LEMON_WEB_RIOT_KEY", "").strip()
