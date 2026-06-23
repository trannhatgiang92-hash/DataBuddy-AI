import argparse
import time
from typing import Dict, List, Any

from alert_manager import AlertManager
from analytics import MarketAnalytics
from config import CHECK_INTERVAL
from csv_logger import CSVLogger
from scanner import TopMarketScanner
from telegram_bot import TelegramBot
from twitter_bot import TwitterBot
from whale_tracker import WhaleTracker
from utils import append_text_log, format_volume, get_timestamp, parse_float


class DataBuddyApp:
    def __init__(self) -> None:
        self.scanner = TopMarketScanner()
        self.csv_logger = CSVLogger()
        self.telegram_bot = TelegramBot()
        self.twitter_bot = TwitterBot()
        self.whale_tracker = WhaleTracker()
        self.alert_manager = AlertManager()
        self.analytics = MarketAnalytics()
        self.previous_top_markets: List[Dict[str, Any]] = []

    def handle_top5_change(self, markets: List[Dict[str, Any]]) -> None:
        timestamp = get_timestamp()
        message = self.scanner.build_terminal_report(markets, timestamp)
        print(message)
        append_text_log(message)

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

        if self.telegram_bot.is_configured():
            text = self.scanner.build_telegram_message(markets, timestamp)
            self.telegram_bot.send_telegram(text)

        if self.twitter_bot.is_configured():
            tweet_text = self._build_twitter_message(markets, timestamp)
            self.twitter_bot.post_to_x(tweet_text)

        whales = self.whale_tracker.detect_whales(markets)
        if whales:
            whale_message = self.whale_tracker.build_whale_alert_message(whales, timestamp)
            print(whale_message)
            append_text_log(whale_message)
            if self.telegram_bot.is_configured():
                self.telegram_bot.send_telegram(whale_message)

            if self.twitter_bot.is_configured():
                self.twitter_bot.post_to_x(whale_message)

        movers = self.analytics.top_movers(markets, self.previous_top_markets, limit=5)
        if movers:
            mover_lines = [
                f"{item['title']} changed {item['change']:.1%} "
                f"({format_volume(item['previous_volume'])} → {format_volume(item['current_volume'])})"
                for item in movers
            ]
            append_text_log("Top movers:\n" + "\n".join(mover_lines))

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
                if top5_changed:
                    self.handle_top5_change(top_markets)
                else:
                    timestamp = get_timestamp()
                    print(f"[{timestamp}] Top 5 markets unchanged.")

                alerts = self.alert_manager.check_volume_alerts(top_markets)
                self.handle_alerts(alerts)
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
