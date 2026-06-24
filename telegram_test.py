import os
import sys
from pathlib import Path

from telegram_bot import TelegramBot


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


def main() -> int:
    load_dotenv(Path(__file__).resolve().parent / ".env")
    bot = TelegramBot()
    if not bot.is_configured():
        print("ERROR: Telegram is not configured.")
        print(f"TELEGRAM_BOT_TOKEN set: {bool(os.getenv('TELEGRAM_BOT_TOKEN'))}")
        print(f"TELEGRAM_CHAT_ID set: {bool(os.getenv('TELEGRAM_CHAT_ID'))}")
        print("Set these environment variables and rerun the script.")
        return 1

    message = "✅ DataBuddy-AI is online and connected successfully."
    success = bot.send_telegram(message)
    if success:
        print("Telegram test message sent successfully.")
        return 0

    print("Failed to send the Telegram test message.")
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
