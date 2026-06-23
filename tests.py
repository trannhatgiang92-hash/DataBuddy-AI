import unittest

from alert_manager import AlertManager
from whale_tracker import WhaleTracker
from decision_engine import DecisionEngine
from sentiment import SentimentAnalyzer
from utils import parse_float


class TestUtils(unittest.TestCase):
    def test_parse_float(self):
        self.assertEqual(parse_float("1,234.50"), 1234.5)
        self.assertEqual(parse_float(None), 0.0)
        self.assertEqual(parse_float("bad"), 0.0)


class TestAlertManager(unittest.TestCase):
    def test_volume_alert(self):
        manager = AlertManager(threshold=0.1)
        markets = [
            {"title": "A", "volume": 100.0},
            {"title": "B", "volume": 50.0},
        ]
        manager.check_volume_alerts(markets)
        markets2 = [
            {"title": "A", "volume": 130.0},
            {"title": "B", "volume": 52.0},
        ]
        alerts = manager.check_volume_alerts(markets2)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["title"], "A")


class TestWhaleTracker(unittest.TestCase):
    def test_whale_volume(self):
        tracker = WhaleTracker(threshold=100.0, change_threshold=0.5)
        markets = [{"title": "X", "volume": 200.0}]
        whales = tracker.detect_whales(markets)
        self.assertEqual(len(whales), 1)

    def test_whale_spike(self):
        tracker = WhaleTracker(threshold=1000.0, change_threshold=0.5)
        markets1 = [{"title": "X", "volume": 100.0}]
        tracker.detect_whales(markets1)
        markets2 = [{"title": "X", "volume": 170.0}]
        whales = tracker.detect_whales(markets2)
        self.assertEqual(len(whales), 1)
        self.assertEqual(whales[0]["trigger"], "spike")


class TestDecisionEngine(unittest.TestCase):
    def test_score_market(self):
        engine = DecisionEngine(SentimentAnalyzer())
        market = {"title": "X", "volume": 200000.0}
        signals = [
            {"title": "X", "signal_type": "whale", "source": "polymarket", "sentiment_score": 0.0, "confidence": 0.0, "reason": ""},
            {"title": "X", "signal_type": "volume_alert", "source": "polymarket", "sentiment_score": 0.0, "confidence": 0.0, "reason": ""},
        ]
        decision = engine.score_market(market, signals)
        self.assertIn("confidence", decision)
        self.assertGreaterEqual(decision["confidence"], 0.0)


class TestSentimentAnalyzer(unittest.TestCase):
    def test_naive_sentiment(self):
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze_text("Strong bull run, buy now")
        self.assertGreater(result["score"], 0)
        result = analyzer.analyze_text("Weak bear crash")
        self.assertLess(result["score"], 0)


if __name__ == "__main__":
    unittest.main()
