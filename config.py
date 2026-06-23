import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

POLY_API_URL = "https://gamma-api.polymarket.com/events"
LOG_FILE = BASE_DIR / "logs.txt"
CSV_FILE = BASE_DIR / "market_history.csv"

TOP_N = 5
CHECK_INTERVAL = 60
WHALE_THRESHOLD = 100000.0
REQUEST_TIMEOUT = 10
ALERT_VOLUME_INCREASE_THRESHOLD = 0.20

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN")
TWITTER_API_URL = "https://api.twitter.com/2/tweets"

TELEGRAM_API_BASE = "https://api.telegram.org"

CSV_HEADERS = ["timestamp", "title", "volume"]
