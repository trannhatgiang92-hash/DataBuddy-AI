from typing import Any, Dict, List, Optional

from sentiment import SentimentAnalyzer
from utils import parse_float


class DecisionEngine:
    def __init__(self, sentiment_analyzer: Optional[SentimentAnalyzer] = None) -> None:
        self.sentiment = sentiment_analyzer or SentimentAnalyzer()

    def score_market(self, market: Dict[str, Any], signals: List[Dict[str, Any]]) -> Dict[str, Any]:
        title = str(market.get("title", "Unknown"))
        volume = parse_float(market.get("volume"))
        base_strength = min(volume / 100000.0, 2.0)
        signal_strength = 0.0
        for signal in signals:
            if signal.get("title") == title:
                if signal.get("signal_type") == "whale":
                    signal_strength += 0.25
                if signal.get("signal_type") == "volume_alert":
                    signal_strength += 0.35
                if signal.get("signal_type") == "sentiment":
                    signal_strength += 0.20

        sentiment_score = 0.0
        text_parts: List[str] = []
        for item in signals:
            if item.get("title") == title and item.get("source") in ("twitter", "reddit", "news"):
                sentiment_score += float(item.get("sentiment_score", 0.0))
                text_parts.append(item.get("reason", ""))

        normalized_sentiment = max(min(sentiment_score / (len(text_parts) or 1.0), 2.0), -2.0)
        confidence = min(max((base_strength + signal_strength + normalized_sentiment) / 4.0, 0.0), 1.0)

        return {
            "title": title,
            "volume": volume,
            "base_strength": base_strength,
            "signal_strength": signal_strength,
            "sentiment_score": normalized_sentiment,
            "confidence": round(confidence, 3),
            "reason": "; ".join([part for part in text_parts if part]),
        }

    def build_decision_message(self, decisions: List[Dict[str, Any]]) -> str:
        lines = ["🤖 Decision Engine Report", ""]
        for item in decisions:
            lines.append(f"{item['title']}")
            lines.append(f"Confidence: {item['confidence']:.2f}")
            lines.append(f"Volume: ${item['volume']:,.2f}")
            lines.append(f"Sentiment: {item['sentiment_score']:.2f}")
            if item['reason']:
                lines.append(f"Reason: {item['reason']}")
            lines.append("")
        return "\n".join(lines).strip()
