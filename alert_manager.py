from typing import Any, Dict, List

from config import ALERT_VOLUME_INCREASE_THRESHOLD
from utils import parse_float


class AlertManager:
    def __init__(self, threshold: float = ALERT_VOLUME_INCREASE_THRESHOLD) -> None:
        self.threshold = threshold
        self.previous_volumes: Dict[str, float] = {}
        self.recent_alerts: List[Dict[str, Any]] = []

    def check_volume_alerts(self, markets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        alerts: List[Dict[str, Any]] = []

        for market in markets:
            title = market.get("title", "Unknown")
            current_volume = parse_float(market.get("volume"))
            previous_volume = self.previous_volumes.get(title)

            if previous_volume and previous_volume > 0:
                change = (current_volume - previous_volume) / previous_volume
                if change > self.threshold:
                    alert = {
                        "title": title,
                        "previous_volume": previous_volume,
                        "current_volume": current_volume,
                        "change": change,
                    }
                    alerts.append(alert)

            self.previous_volumes[title] = current_volume

        self.recent_alerts = alerts
        return alerts

    def get_latest_alerts(self, limit: int = 5) -> List[Dict[str, Any]]:
        return self.recent_alerts[:limit]
