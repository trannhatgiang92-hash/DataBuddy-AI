from typing import Any, Dict, List

from config import WHALE_THRESHOLD
from utils import parse_float


class WhaleTracker:
    def __init__(self, threshold: float = WHALE_THRESHOLD) -> None:
        self.threshold = threshold
        self.recent_whale_markets: List[Dict[str, Any]] = []

    def detect_whales(self, markets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        whale_markets: List[Dict[str, Any]] = []

        for market in markets:
            title = market.get("title", "Unknown")
            volume = parse_float(market.get("volume"))
            if volume >= self.threshold:
                whale_markets.append(
                    {
                        "title": title,
                        "volume": volume,
                        "threshold": self.threshold,
                    }
                )

        self.recent_whale_markets = whale_markets
        return whale_markets

    def build_whale_alert_message(self, whales: List[Dict[str, Any]], timestamp: str) -> str:
        lines = ["🐳 Whale Alerts", f"Time: {timestamp}", ""]
        for whale in whales:
            lines.append(f"{whale['title']}")
            lines.append(f"Volume: ${whale['volume']:,.2f}")
            lines.append("")
        return "\n".join(lines).strip()

    def get_recent_whales(self, limit: int = 5) -> List[Dict[str, Any]]:
        return self.recent_whale_markets[:limit]
