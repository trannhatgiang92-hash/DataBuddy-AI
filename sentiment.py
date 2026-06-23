import os
import re
from typing import Any, Dict, List, Optional

import requests

from config import (
    NEWS_API_URL,
    NEWS_API_KEY,
    REDDIT_API_URL,
    REDDIT_USER_AGENT,
    TWITTER_SEARCH_URL,
)


class SentimentAnalyzer:
    def __init__(self, openai_api_key: Optional[str] = None) -> None:
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")

    @staticmethod
    def _normalize_text(text: str) -> str:
        return re.sub(r"\s+", " ", text or "").strip().lower()

    @staticmethod
    def _naive_sentiment(text: str) -> Dict[str, float]:
        text_norm = SentimentAnalyzer._normalize_text(text)
        positive = sum(word in text_norm for word in ["bull", "buy", "win", "strong", "surge", "up", "raise"])
        negative = sum(word in text_norm for word in ["bear", "sell", "weak", "drop", "down", "crash", "fall"])
        score = float(positive - negative)
        return {"positive": float(positive), "negative": float(negative), "score": score}

    def analyze_text(self, text: str) -> Dict[str, Any]:
        if not text:
            return {"positive": 0.0, "negative": 0.0, "score": 0.0}
        return self._naive_sentiment(text)

    def fetch_news_sentiment(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        if not NEWS_API_KEY:
            return []

        params = {
            "q": query,
            "apiKey": NEWS_API_KEY,
            "pageSize": limit,
            "language": "en",
        }
        response = requests.get(NEWS_API_URL, params=params, timeout=15)
        response.raise_for_status()
        items = response.json().get("articles", [])
        return [
            {
                "query": query,
                "source": item.get("source", {}).get("name", "news"),
                "title": item.get("title", ""),
                "description": item.get("description", ""),
                "url": item.get("url", ""),
                "sentiment": self.analyze_text(" ".join([item.get("title", ""), item.get("description", "")])),
            }
            for item in items
        ]

    def fetch_twitter_sentiment(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        params = {
            "query": query,
            "max_results": limit,
            "tweet.fields": "text,public_metrics,created_at",
        }
        headers = {
            "Authorization": f"Bearer {os.getenv('TWITTER_BEARER_TOKEN', '')}",
        }
        if not headers["Authorization"]:
            return []

        response = requests.get(TWITTER_SEARCH_URL, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        tweets = response.json().get("data", [])
        return [
            {
                "query": query,
                "source": "twitter",
                "text": tweet.get("text", ""),
                "created_at": tweet.get("created_at", ""),
                "sentiment": self.analyze_text(tweet.get("text", "")),
            }
            for tweet in tweets
        ]

    def fetch_reddit_sentiment(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        headers = {"User-Agent": REDDIT_USER_AGENT}
        params = {"q": query, "limit": limit, "sort": "relevance"}
        response = requests.get(REDDIT_API_URL, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        posts = response.json().get("data", {}).get("children", [])
        return [
            {
                "query": query,
                "source": "reddit",
                "title": post["data"].get("title", ""),
                "text": post["data"].get("selftext", ""),
                "sentiment": self.analyze_text(" ".join([post["data"].get("title", ""), post["data"].get("selftext", "")])),
            }
            for post in posts
        ]

    @staticmethod
    def aggregate_sentiment(items: List[Dict[str, Any]]) -> Dict[str, float]:
        total_score = sum(item.get("sentiment", {}).get("score", 0.0) for item in items)
        positive = sum(item.get("sentiment", {}).get("positive", 0.0) for item in items)
        negative = sum(item.get("sentiment", {}).get("negative", 0.0) for item in items)
        count = float(len(items)) or 1.0
        return {
            "positive": positive / count,
            "negative": negative / count,
            "score": total_score / count,
        }
