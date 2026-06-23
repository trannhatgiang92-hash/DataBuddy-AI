from typing import Any, Dict, List

from config import POLY_API_URL
from utils import parse_float, safe_request


class PolymarketClient:
    def __init__(self, api_url: str = POLY_API_URL) -> None:
        self.api_url = api_url

    def get_events(self) -> List[Dict[str, Any]]:
        response = safe_request(self.api_url)
        data = response.json()
        if not isinstance(data, list):
            raise ValueError("Polymarket response was not a list")
        return data

    @staticmethod
    def sort_by_volume(events: List[Dict[str, Any]], limit: int = 5) -> List[Dict[str, Any]]:
        return sorted(
            events,
            key=lambda item: parse_float(item.get("volume")),
            reverse=True,
        )[:limit]


if __name__ == "__main__":
    client = PolymarketClient()
    events = client.get_events()
    top_5 = client.sort_by_volume(events)
    print("Top 5 Polymarket events by volume:")
    for index, market in enumerate(top_5, start=1):
        title = market.get("title", "Unknown")
        volume = parse_float(market.get("volume"))
        print(f"{index}. {title} — {volume:,.2f}")
