from typing import Any, Dict, List, Tuple

from utils import parse_float


class MarketAnalytics:
    @staticmethod
    def highest_volume(markets: List[Dict[str, Any]]) -> Tuple[str, float]:
        best = None
        highest_volume = 0.0

        for market in markets:
            volume = parse_float(market.get("volume"))
            if best is None or volume > highest_volume:
                best = market
                highest_volume = volume

        title = best.get("title", "Unknown") if best else "Unknown"
        return title, highest_volume

    @staticmethod
    def average_volume(markets: List[Dict[str, Any]]) -> float:
        if not markets:
            return 0.0

        values = [parse_float(market.get("volume")) for market in markets]
        return sum(values) / len(values)

    @staticmethod
    def count_top1_occurrences(history: List[Dict[str, Any]]) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        seen_timestamps: set = set()

        for row in history:
            timestamp = row.get("timestamp")
            if timestamp in seen_timestamps:
                continue
            seen_timestamps.add(timestamp)
            title = row.get("title", "Unknown")
            counts[title] = counts.get(title, 0) + 1

        return counts

    @staticmethod
    def top1_trend(history: List[Dict[str, Any]], limit: int = 5) -> List[Tuple[str, int]]:
        counts = MarketAnalytics.count_top1_occurrences(history)
        sorted_counts = sorted(counts.items(), key=lambda item: item[1], reverse=True)
        return sorted_counts[:limit]

    @staticmethod
    def market_volume_trend(history: List[Dict[str, Any]], title: str) -> List[Tuple[str, float]]:
        trend: List[Tuple[str, float]] = []

        for row in history:
            if row.get("title") == title:
                volume = parse_float(row.get("volume"))
                trend.append((row.get("timestamp", ""), volume))

        return trend

    @staticmethod
    def top_movers(
        current_markets: List[Dict[str, Any]],
        previous_markets: List[Dict[str, Any]],
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        previous_map = {
            market.get("title", ""): parse_float(market.get("volume"))
            for market in previous_markets
        }

        movers: List[Dict[str, Any]] = []

        for market in current_markets:
            title = market.get("title", "Unknown")
            current_volume = parse_float(market.get("volume"))
            previous_volume = previous_map.get(title, 0.0)

            if previous_volume > 0:
                change = (current_volume - previous_volume) / previous_volume
            else:
                change = 0.0

            movers.append(
                {
                    "title": title,
                    "previous_volume": previous_volume,
                    "current_volume": current_volume,
                    "change": change,
                }
            )

        movers.sort(key=lambda item: item["change"], reverse=True)
        return movers[:limit]
