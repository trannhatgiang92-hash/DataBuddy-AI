import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

POLY_API_URL = "https://gamma-api.polymarket.com/events"
LOG_FILE = BASE_DIR / "logs.txt"
CSV_FILE = BASE_DIR / "market_history.csv"
SIGNAL_FILE = BASE_DIR / "signals.csv"
ANALYTICS_FILE = BASE_DIR / "analytics.csv"

TOP_N = 5
CHECK_INTERVAL = 60
WHALE_THRESHOLD = 100000.0
WHALE_CHANGE_THRESHOLD = 0.50
WHALE_MIN_USD = float(os.getenv("WHALE_MIN_USD", "100000.0"))
WHALE_CURRENCIES = ["BTC", "ETH", "SOL", "USDT"]
COINGECKO_API_URL = "https://api.coingecko.com/api/v3"
BINANCE_API_URL = "https://api.binance.com/api/v3"
REQUEST_TIMEOUT = 10
ALERT_VOLUME_INCREASE_THRESHOLD = 0.20

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN")
TWITTER_API_URL = "https://api.twitter.com/2/tweets"

TELEGRAM_API_BASE = "https://api.telegram.org"

NEWS_API_URL = "https://newsapi.org/v2/everything"
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
REDDIT_API_URL = "https://www.reddit.com/search.json"
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "DataBuddyAI/1.0")
TWITTER_SEARCH_URL = "https://api.twitter.com/2/tweets/search/recent"

CSV_HEADERS = ["timestamp", "title", "volume"]
SIGNAL_HEADERS = [
    "timestamp",
    "title",
    "signal_type",
    "source",
    "sentiment_score",
    "confidence",
    "reason",
    "amount_usd",
    "direction",
    "classification",
    "score",
    "blockchain",
    "from_owner_type",
    "to_owner_type",
]
ANALYTICS_HEADERS = ["timestamp", "metric", "value", "details"]
