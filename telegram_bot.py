import os
import requests
from typing import Any, Dict, Optional

from config import TELEGRAM_API_BASE, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


class TelegramBot:
    def __init__(self, token: Optional[str] = None, chat_id: Optional[str] = None) -> None:
        self.token = token or os.getenv("TELEGRAM_BOT_TOKEN") or TELEGRAM_BOT_TOKEN
        self.chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID") or TELEGRAM_CHAT_ID

    def is_configured(self) -> bool:
        return bool(self.token and self.chat_id)

    def send_telegram(self, message: str) -> bool:
        if not self.is_configured():
            print("[Telegram] Bot is not configured. Skipping notification.")
            return False

        url = f"{TELEGRAM_API_BASE}/bot{self.token}/sendMessage"
        payload: Dict[str, Any] = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }

        try:
            response = requests.post(url, json=payload, timeout=15)
            response.raise_for_status()
            return True
        except requests.RequestException as exc:
            print(f"[Telegram] Failed to send message: {exc}")
            return False

    def build_top5_message(self, markets: list, timestamp: str) -> str:
        lines = ["🔥 <b>Top 5 Markets</b>", f"<b>Time:</b> {timestamp}", ""]
        for index, market in enumerate(markets, start=1):
            lines.append(f"{index}. <b>{market.get('title', 'Unknown')}</b>")
            lines.append(f"Volume: {market.get('volume', 0)}")
            lines.append("")
        lines.append("Powered by DataBuddy-AI")
        return "\n".join(lines).strip()
