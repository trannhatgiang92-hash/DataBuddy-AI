from typing import Any, Dict, Optional

import requests

from config import TWITTER_API_URL, TWITTER_BEARER_TOKEN


class TwitterBot:
    def __init__(self, bearer_token: Optional[str] = None) -> None:
        self.bearer_token = bearer_token or TWITTER_BEARER_TOKEN

    def is_configured(self) -> bool:
        return bool(self.bearer_token)

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.bearer_token}",
            "Content-Type": "application/json",
        }

    def build_post(self, message: str) -> Dict[str, Any]:
        return {"text": message}

    def post_to_x(self, message: str) -> bool:
        if not self.is_configured():
            print("[X] Twitter/X bot is not configured. Skipping notification.")
            return False

        payload = self.build_post(message)
        try:
            response = requests.post(
                TWITTER_API_URL,
                json=payload,
                headers=self._get_headers(),
                timeout=15,
            )
            response.raise_for_status()
            return True
        except requests.RequestException as exc:
            print(f"[X] Failed to post message: {exc}")
            return False
