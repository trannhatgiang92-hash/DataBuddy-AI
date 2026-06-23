from typing import Any, Dict, List, Optional

from config import WHALE_CHANGE_THRESHOLD, WHALE_THRESHOLD
from utils import parse_float


class WhaleTracker:
    def __init__(
        self,
        threshold: float = WHALE_THRESHOLD,
        change_threshold: float = WHALE_CHANGE_THRESHOLD,
    ) -> None:
        self.threshold = threshold
        self.change_threshold = change_threshold
        self.previous_volumes: Dict[str, float] = {}
        self.recent_whale_markets: List[Dict[str, Any]] = []

    def detect_whales(self, markets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        whale_markets: List[Dict[str, Any]] = []

        for market in markets:
            title = market.get("title", "Unknown")
            volume = parse_float(market.get("volume"))
            previous_volume = self.previous_volumes.get(title)
            volume_change: Optional[float] = None

            if previous_volume and previous_volume > 0:
                volume_change = (volume - previous_volume) / previous_volume

            if volume >= self.threshold or (
                volume_change is not None and volume_change >= self.change_threshold
            ):
                whale_markets.append(
                    {
                        "title": title,
                        "volume": volume,
                        "previous_volume": previous_volume or 0.0,
                        "change": volume_change if volume_change is not None else 0.0,
                        "threshold": self.threshold,
                        "trigger": "volume" if volume >= self.threshold else "spike",
                    }
                )

            self.previous_volumes[title] = volume

        self.recent_whale_markets = whale_markets
        return whale_markets

    def build_whale_alert_message(self, whales: List[Dict[str, Any]], timestamp: str) -> str:
        lines = ["🐳 Whale Alerts", f"Time: {timestamp}", ""]
        for whale in whales:
            lines.append(f"<b>{whale['title']}</b>")
            lines.append(f"Volume: ${whale['volume']:,.2f}")
            if whale["change"]:
                lines.append(f"Change: {whale['change']:.1%}")
            lines.append(f"Trigger: {whale['trigger']}")
            lines.append("")
        return "\n".join(lines).strip()

    def get_recent_whales(self, limit: int = 5) -> List[Dict[str, Any]]:
        return self.recent_whale_markets[:limit]
