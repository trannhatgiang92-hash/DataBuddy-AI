import argparse
import time
from typing import Dict, List, Any

from alert_manager import AlertManager
from analytics import MarketAnalytics
from config import CHECK_INTERVAL
from csv_logger import CSVLogger
from data_store import AnalyticsStore, SignalStore
from decision_engine import DecisionEngine
from scanner import TopMarketScanner
from sentiment import SentimentAnalyzer
from telegram_bot import TelegramBot
from twitter_bot import TwitterBot
from whale_tracker import WhaleTracker
from utils import append_text_log, format_volume, get_timestamp, parse_float


class DataBuddyApp:
    def __init__(self) -> None:
        self.scanner = TopMarketScanner()
        self.csv_logger = CSVLogger()
        self.signal_store = SignalStore()
        self.analytics_store = AnalyticsStore()
        self.telegram_bot = TelegramBot()
        self.twitter_bot = TwitterBot()
        self.whale_tracker = WhaleTracker()
        self.alert_manager = AlertManager()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.decision_engine = DecisionEngine(self.sentiment_analyzer)
        self.analytics = MarketAnalytics()
        self.previous_top_markets: List[Dict[str, Any]] = []

    def process_market_cycle(self, markets: List[Dict[str, Any]], top5_changed: bool) -> None:
        timestamp = get_timestamp()

        rows = [
            {
                "timestamp": timestamp,
                "title": market.get("title", "Unknown"),
                "volume": f"{parse_float(market.get('volume')):.2f}",
            }
            for market in markets
        ]
        appended = self.csv_logger.append_rows(rows)
        print(f"[CSV] Appended {appended} new row(s).")

        if top5_changed:
            summary = self.scanner.build_terminal_report(markets, timestamp)
            print(summary)
            append_text_log(summary)
            if self.telegram_bot.is_configured():
                self.telegram_bot.send_telegram(self.scanner.build_telegram_message(markets, timestamp))
            if self.twitter_bot.is_configured():
                self.twitter_bot.post_to_x(self._build_twitter_message(markets, timestamp))
        else:
            print(f"[{timestamp}] Top 5 markets unchanged.")

        alerts = self.alert_manager.check_volume_alerts(markets)
        self.handle_alerts(alerts)

        print("[WhaleTracker] Using free CoinGecko + Binance whale detection.")
        whales = self.whale_tracker.detect_whales(markets)
        whale_signals: List[Dict[str, Any]] = []
        if whales:
            whale_message = self.whale_tracker.build_whale_alert_message(whales, timestamp)
            print(whale_message)
            append_text_log(whale_message)
            whale_signals = []
            for whale in whales:
                whale_signals.append(
                    {
                        "timestamp": timestamp,
                        "title": whale.get("title", whale.get("symbol", "Unknown")),
                        "signal_type": "whale",
                        "source": "free_whale_tracker",
                        "sentiment_score": 0.0,
                        "confidence": 0.0,
                        "reason": f"{whale.get('direction', 'Unknown')} {whale.get('classification', 'Neutral')}",
                        "amount_usd": f"{float(whale.get('amount_usd', 0.0)):.2f}",
                        "direction": whale.get("direction", "Unknown"),
                        "classification": whale.get("classification", "Neutral"),
                        "score": f"{float(whale.get('score', 0.0)):.1f}",
                        "blockchain": whale.get("blockchain", ""),
                        "from_owner_type": whale.get("from_owner_type", ""),
                        "to_owner_type": whale.get("to_owner_type", ""),
                    }
                )
            self.signal_store.append_signals(whale_signals)
            if self.telegram_bot.is_configured():
                self.telegram_bot.send_telegram(whale_message)
            if self.twitter_bot.is_configured():
                self.twitter_bot.post_to_x(whale_message)

        current_signals: List[Dict[str, Any]] = []
        current_signals.extend(whale_signals)

        alert_signals = [
            {
                "timestamp": timestamp,
                "title": alert["title"],
                "signal_type": "volume_alert",
                "source": "polymarket",
                "sentiment_score": 0.0,
                "confidence": 0.0,
                "reason": f"Volume up {alert['change']:.1%} from {format_volume(alert['previous_volume'])} to {format_volume(alert['current_volume'])}",
            }
            for alert in self.alert_manager.recent_alerts
        ]
        current_signals.extend(alert_signals)

        sentiment_items: List[Dict[str, Any]] = []
        for market in markets:
            query = market.get("title", "")
            if not query:
                continue
            sentiment_items.extend(self.sentiment_analyzer.fetch_news_sentiment(query, limit=2))
            sentiment_items.extend(self.sentiment_analyzer.fetch_twitter_sentiment(query, limit=2))
            sentiment_items.extend(self.sentiment_analyzer.fetch_reddit_sentiment(query, limit=2))

        aggregated = self.sentiment_analyzer.aggregate_sentiment(sentiment_items)
        self.analytics_store.append_rows(
            [
                {
                    "timestamp": timestamp,
                    "metric": "sentiment_score",
                    "value": f"{aggregated['score']:.4f}",
                    "details": {
                        "positive": aggregated["positive"],
                        "negative": aggregated["negative"],
                    },
                }
            ]
        )

        sentiment_signals = []
        for item in sentiment_items:
            sentiment_signals.append(
                {
                    "timestamp": timestamp,
                    "title": item.get("query", "Unknown"),
                    "signal_type": "sentiment",
                    "source": item.get("source", "unknown"),
                    "sentiment_score": float(item.get("sentiment", {}).get("score", 0.0)),
                    "confidence": 0.0,
                    "reason": item.get("title", item.get("text", ""))[:200],
                }
            )
        current_signals.extend(sentiment_signals)
        self.signal_store.append_signals(current_signals)

        decisions = [
            self.decision_engine.score_market(market, current_signals)
            for market in markets
        ]
        self.analytics_store.append_rows(
            [
                {
                    "timestamp": timestamp,
                    "metric": "decision_confidence",
                    "value": f"{decision['confidence']:.3f}",
                    "details": decision,
                }
                for decision in decisions
            ]
        )

        if self.telegram_bot.is_configured() and decisions:
            decision_message = self.decision_engine.build_decision_message(decisions)
            self.telegram_bot.send_telegram(decision_message)

        self.previous_top_markets = markets

    def _build_twitter_message(self, markets: List[Dict[str, Any]], timestamp: str) -> str:
        lines = [f"Top 5 Polymarket markets as of {timestamp}:"]
        for index, market in enumerate(markets, start=1):
            title = str(market.get('title', 'Unknown')).strip()
            if len(title) > 60:
                title = title[:57].rstrip() + "..."
            lines.append(f"{index}. {title} — ${parse_float(market.get('volume')):,.0f}")
        lines.append("#Polymarket #DataBuddyAI")
        tweet_text = "\n".join(lines)
        return tweet_text if len(tweet_text) <= 280 else tweet_text[:277].rstrip() + "..."

    def handle_alerts(self, alerts: List[Dict[str, Any]]) -> None:
        if not alerts:
            return

        lines = ["🚨 Volume Alerts"]
        for alert in alerts:
            lines.append(
                f"{alert['title']}: {alert['change']:.1%} increase "
                f"({format_volume(alert['previous_volume'])} → {format_volume(alert['current_volume'])})"
            )
        alert_message = "\n".join(lines)
        print(alert_message)
        append_text_log(alert_message)

        if self.telegram_bot.is_configured():
            self.telegram_bot.send_telegram(alert_message)
        if self.twitter_bot.is_configured():
            self.twitter_bot.post_to_x(alert_message)

    def run(self, iterations: int | None = None) -> None:
        print("Starting DataBuddy-AI scanner.")
        loop_count = 0

        while iterations is None or loop_count < iterations:
            try:
                top_markets, top5_changed = self.scanner.scan()
                self.process_market_cycle(top_markets, top5_changed)
            except Exception as exc:
                timestamp = get_timestamp()
                error_message = f"[{timestamp}] Unexpected error: {exc}"
                print(error_message)
                append_text_log(error_message)

            loop_count += 1
            if iterations is not None and loop_count >= iterations:
                break
            time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run DataBuddy-AI Polymarket scanner")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run a single scan cycle and exit",
    )
    args = parser.parse_args()
    app = DataBuddyApp()
    app.run(iterations=1 if args.once else None)
