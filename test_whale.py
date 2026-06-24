import os
import unittest
from unittest.mock import patch

from telegram_bot import TelegramBot
from whale_tracker import WhaleTracker


class TestWhaleTrackerIntegration(unittest.TestCase):
    def test_score_alert_strong_bullish(self):
        tracker = WhaleTracker(min_usd=100000.0)
        classification, score = tracker.score_alert("Exchange Outflow", 500000.0)
        self.assertEqual(classification, "Strong Bullish")
        self.assertGreaterEqual(score, 85.0)

    def test_score_alert_strong_bearish(self):
        tracker = WhaleTracker(min_usd=100000.0)
        classification, score = tracker.score_alert("Exchange Inflow", 500000.0)
        self.assertEqual(classification, "Strong Bearish")
        self.assertLessEqual(score, 15.0)

    def test_build_whale_alert_message(self):
        tracker = WhaleTracker(min_usd=100000.0)
        notifications = [
            {
                "symbol": "BTC",
                "amount": 10.0,
                "amount_usd": 300000.0,
                "direction": "Exchange Outflow",
                "classification": "Strong Bullish",
                "score": 88.5,
                "from_owner_type": "Whale",
                "to_owner_type": "Exchange",
                "blockchain": "ETH",
            }
        ]
        message = tracker.build_whale_alert_message(notifications, "2026-06-24 12:00:00")
        self.assertIn("BTC", message)
        self.assertIn("Strong Bullish", message)
        self.assertIn("$300,000.00", message)

    @patch("whale_tracker.WhaleTracker._fetch_coingecko_coin_data")
    @patch("whale_tracker.WhaleTracker._fetch_binance_exchange_volume")
    def test_fetch_free_whale_signals(self, mock_exchange_volume, mock_coin_data):
        mock_coin_data.return_value = {
            "market_data": {
                "total_volume": {"usd": 200000.0},
                "price_change_percentage_24h": 5.0,
                "current_price": {"usd": 30000.0},
            }
        }
        mock_exchange_volume.return_value = 150000.0

        tracker = WhaleTracker(min_usd=100000.0)
        alerts = tracker.fetch_free_whale_signals()

        self.assertTrue(len(alerts) >= 1)
        self.assertEqual(alerts[0]["direction"], "Exchange Outflow")
        self.assertEqual(alerts[0]["classification"], "Bullish")


class TestTelegramDelivery(unittest.TestCase):
    @patch("telegram_bot.requests.post")
    def test_send_telegram_success(self, mock_post):
        os.environ["TELEGRAM_BOT_TOKEN"] = "dummy"
        os.environ["TELEGRAM_CHAT_ID"] = "123"
        mock_response = mock_post.return_value
        mock_response.raise_for_status.return_value = None

        bot = TelegramBot()
        result = bot.send_telegram("Test message")
        self.assertTrue(result)
        mock_post.assert_called_once()

    def test_is_configured_with_env(self):
        os.environ["TELEGRAM_BOT_TOKEN"] = "dummy"
        os.environ["TELEGRAM_CHAT_ID"] = "123"
        bot = TelegramBot()
        self.assertTrue(bot.is_configured())


if __name__ == "__main__":
    unittest.main()
