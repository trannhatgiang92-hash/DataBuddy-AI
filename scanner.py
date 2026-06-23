from typing import Any, Dict, List, Tuple

from polymarket import PolymarketClient
from utils import format_volume, get_timestamp


class TopMarketScanner:
    def __init__(self, top_n: int = 5, client: PolymarketClient = None) -> None:
        self.top_n = top_n
        self.client = client or PolymarketClient()
        self.current_top_ids: List[str] = []
        self.current_top_markets: List[Dict[str, Any]] = []

    @staticmethod
    def _market_signature(event: Dict[str, Any]) -> str:
        return str(event.get("id") or event.get("title") or "")

    def get_top_markets(self) -> List[Dict[str, Any]]:
        events = self.client.get_events()
        return self.client.sort_by_volume(events, limit=self.top_n)

    def has_top5_changed(self, markets: List[Dict[str, Any]]) -> bool:
        incoming_ids = [self._market_signature(item) for item in markets]
        changed = incoming_ids != self.current_top_ids
        if changed:
            self.current_top_ids = incoming_ids
            self.current_top_markets = markets
        return changed

    def scan(self) -> Tuple[List[Dict[str, Any]], bool]:
        top_markets = self.get_top_markets()
        changed = self.has_top5_changed(top_markets)
        return top_markets, changed

    def build_terminal_report(self, markets: List[Dict[str, Any]], timestamp: str) -> str:
        lines = ["🔥 Top 5 Markets", f"Time: {timestamp}", ""]
        for index, market in enumerate(markets, start=1):
            lines.append(f"{index}. {market.get('title', 'Unknown')}")
            lines.append(f"Volume: {format_volume(market.get('volume', 0))}")
            lines.append("")
        return "\n".join(lines).strip()

    def build_telegram_message(self, markets: List[Dict[str, Any]], timestamp: str) -> str:
        return self.build_terminal_report(markets, timestamp)


if __name__ == "__main__":
    scanner = TopMarketScanner()
    markets, changed = scanner.scan()
    print(scanner.build_terminal_report(markets, get_timestamp()))
