import os
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from config import (
    BINANCE_API_URL,
    COINGECKO_API_URL,
    WHALE_CURRENCIES,
    WHALE_MIN_USD,
)
from utils import format_volume, get_timestamp, parse_float, safe_request


class WhaleTracker:
    def __init__(
        self,
        min_usd: Optional[float] = None,
        currencies: Optional[List[str]] = None,
        threshold: Optional[float] = None,
        change_threshold: Optional[float] = None,
    ) -> None:
        self.min_usd = float(min_usd or os.getenv("WHALE_MIN_USD") or WHALE_MIN_USD)
        self.currencies = currencies or WHALE_CURRENCIES
        self.threshold = threshold
        self.change_threshold = change_threshold
        self.previous_volumes: Dict[str, float] = {}
        self.recent_whale_transactions: List[Dict[str, Any]] = []
        self.last_checked = datetime.utcnow() - timedelta(minutes=15)

    def detect_whales(self, markets: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
        if markets is not None:
            return self._process_market_volumes(markets)
        return self.fetch_free_whale_signals()

    def _process_transactions(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        alerts: List[Dict[str, Any]] = []

        for tx in transactions:
            tx_id = str(tx.get("id") or tx.get("hash") or tx.get("transaction_hash") or "")
            if not tx_id or tx_id in self.processed_ids:
                continue

            self.processed_ids.add(tx_id)
            direction = self._classify_exchange_direction(tx)
            amount = parse_float(tx.get("amount") or tx.get("quantity") or tx.get("token_amount") or 0.0)
            amount_usd = parse_float(tx.get("amount_usd") or tx.get("value_usd") or tx.get("usd_value") or 0.0)
            symbol = str(tx.get("symbol") or tx.get("currency") or "").upper()
            blockchain = str(tx.get("blockchain") or tx.get("chain") or "").upper()
            from_owner_type = str(tx.get("from", {}).get("owner_type") or tx.get("from_owner_type") or "").title()
            to_owner_type = str(tx.get("to", {}).get("owner_type") or tx.get("to_owner_type") or "").title()
            classification, score = self.score_alert(direction, amount_usd)
            timestamp = get_timestamp("%Y-%m-%d %H:%M:%S")

            alerts.append(
                {
                    "id": tx_id,
                    "timestamp": timestamp,
                    "blockchain": blockchain,
                    "symbol": symbol,
                    "amount": amount,
                    "amount_usd": amount_usd,
                    "direction": direction,
                    "classification": classification,
                    "score": score,
                    "from_owner_type": from_owner_type,
                    "to_owner_type": to_owner_type,
                    "raw": tx,
                }
            )

        self.recent_whale_transactions = sorted(alerts, key=lambda item: item["amount_usd"], reverse=True)
        self.last_checked = datetime.utcnow()
        return self.recent_whale_transactions

    def fetch_free_whale_signals(self) -> List[Dict[str, Any]]:
        alerts: List[Dict[str, Any]] = []
        for symbol in WHALE_CURRENCIES:
            try:
                coin_id = self._symbol_to_coin_id(symbol)
                data = self._fetch_coingecko_coin_data(coin_id)
                if not data:
                    continue

                volume_24h = parse_float(
                    data.get("market_data", {}).get("total_volume", {}).get("usd", 0.0)
                )
                price_change_24h = parse_float(
                    data.get("market_data", {}).get("price_change_percentage_24h", 0.0)
                )
                exchange_volume = self._fetch_binance_exchange_volume(symbol)
                direction = self._infer_direction(price_change_24h, exchange_volume)
                classification, score = self.score_alert(direction, max(exchange_volume, volume_24h))

                alerts.append(
                    {
                        "id": f"free-{symbol}-{datetime.utcnow().timestamp()}",
                        "timestamp": get_timestamp("%Y-%m-%d %H:%M:%S"),
                        "blockchain": symbol,
                        "symbol": symbol,
                        "amount": exchange_volume or volume_24h,
                        "amount_usd": volume_24h,
                        "direction": direction,
                        "classification": classification,
                        "score": score,
                        "from_owner_type": "Public Data",
                        "to_owner_type": "Exchange Flow",
                        "raw": {
                            "price_change_24h": price_change_24h,
                            "volume_24h": volume_24h,
                            "exchange_volume": exchange_volume,
                        },
                    }
                )
            except Exception:
                continue

        self.recent_whale_transactions = alerts
        return alerts

    def _symbol_to_coin_id(self, symbol: str) -> str:
        mapping = {
            "BTC": "bitcoin",
            "ETH": "ethereum",
            "SOL": "solana",
            "USDT": "tether",
        }
        return mapping.get(symbol.upper(), symbol.lower())

    def _fetch_coingecko_coin_data(self, coin_id: str) -> Dict[str, Any]:
        url = f"{COINGECKO_API_URL}/coins/{coin_id}"
        params = {
            "localization": "false",
            "tickers": "false",
            "market_data": "true",
            "community_data": "false",
            "developer_data": "false",
            "sparkline": "false",
        }
        response = safe_request(url, params=params)
        return response.json()

    def _fetch_binance_exchange_volume(self, symbol: str) -> float:
        pair = self._map_symbol_to_binance_pair(symbol)
        if not pair:
            return 0.0

        url = f"{BINANCE_API_URL}/ticker/24hr"
        params = {"symbol": pair}
        response = safe_request(url, params=params)
        payload = response.json()
        return parse_float(payload.get("quoteVolume", 0.0))

    def _map_symbol_to_binance_pair(self, symbol: str) -> Optional[str]:
        if symbol.upper() == "BTC":
            return "BTCUSDT"
        if symbol.upper() == "ETH":
            return "ETHUSDT"
        if symbol.upper() == "SOL":
            return "SOLUSDT"
        return None

    def _infer_direction(self, price_change_24h: float, exchange_volume: float) -> str:
        if exchange_volume >= self.min_usd and price_change_24h < 0:
            return "Exchange Inflow"
        if exchange_volume >= self.min_usd and price_change_24h > 0:
            return "Exchange Outflow"
        return "Neutral"

    def _process_market_volumes(self, markets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        whale_markets: List[Dict[str, Any]] = []

        for market in markets:
            title = market.get("title", "Unknown")
            volume = parse_float(market.get("volume"))
            previous_volume = self.previous_volumes.get(title)
            volume_change: float = 0.0

            threshold_value = float(self.threshold) if self.threshold is not None else WHALE_MIN_USD
            spike_threshold = float(self.change_threshold) if self.change_threshold is not None else 0.5

            if previous_volume and previous_volume > 0:
                volume_change = (volume - previous_volume) / previous_volume

            if volume >= threshold_value or volume_change >= spike_threshold:
                whale_markets.append(
                    {
                        "id": title,
                        "timestamp": get_timestamp("%Y-%m-%d %H:%M:%S"),
                        "blockchain": "POLY",
                        "symbol": title,
                        "amount": volume,
                        "amount_usd": volume,
                        "direction": "Unknown",
                        "classification": "Neutral",
                        "score": 50.0,
                        "from_owner_type": "Unknown",
                        "to_owner_type": "Unknown",
                        "trigger": "volume" if volume >= threshold_value else "spike",
                        "raw": market,
                    }
                )

            self.previous_volumes[title] = volume

        self.recent_whale_transactions = whale_markets
        return whale_markets

    def _classify_exchange_direction(self, tx: Dict[str, Any]) -> str:
        from_owner = str(tx.get("from", {}).get("owner_type") or tx.get("from_owner_type") or "").lower()
        to_owner = str(tx.get("to", {}).get("owner_type") or tx.get("to_owner_type") or "").lower()

        if to_owner == "exchange" and from_owner != "exchange":
            return "Exchange Inflow"
        if from_owner == "exchange" and to_owner != "exchange":
            return "Exchange Outflow"

        direction = str(tx.get("direction") or "").lower()
        if direction == "in":
            return "Exchange Inflow"
        if direction == "out":
            return "Exchange Outflow"

        return "Unknown"

    def score_alert(self, direction: str, amount_usd: float) -> Tuple[str, float]:
        normalized = max(0.0, min(amount_usd / max(self.min_usd, 1.0), 4.0))

        if direction == "Exchange Outflow":
            score = min(100.0, 50.0 + normalized * 12.5)
        elif direction == "Exchange Inflow":
            score = max(0.0, 50.0 - normalized * 12.5)
        else:
            score = 50.0

        score = round(score, 1)
        classification = self.classify_score(direction, score)
        return classification, score

    def classify_score(self, direction: str, score: float) -> str:
        if direction == "Exchange Outflow":
            if score >= 85:
                return "Strong Bullish"
            if score >= 65:
                return "Bullish"
            if score >= 45:
                return "Neutral"
            return "Bearish"

        if direction == "Exchange Inflow":
            if score <= 15:
                return "Strong Bearish"
            if score <= 35:
                return "Bearish"
            if score <= 55:
                return "Neutral"
            return "Bullish"

        if score >= 80:
            return "Strong Bullish"
        if score >= 60:
            return "Bullish"
        if score >= 40:
            return "Neutral"
        if score >= 20:
            return "Bearish"
        return "Strong Bearish"

    def build_whale_alert_message(self, alerts: List[Dict[str, Any]], timestamp: str) -> str:
        lines: List[str] = ["🐋 <b>Whale Activity Alert</b>", f"<b>Time:</b> {timestamp}", ""]
        for alert in alerts:
            lines.append(f"<b>{alert['symbol']}</b> — {alert['direction']}")
            lines.append(
                f"Amount: {alert['amount']:,.4f} {alert['symbol']} (~{format_volume(alert['amount_usd'])})"
            )
            lines.append(f"Score: {alert['score']:.1f} ({alert['classification']})")
            lines.append(f"Flow: {alert['from_owner_type']} → {alert['to_owner_type']}")
            if alert.get("blockchain"):
                lines.append(f"Chain: {alert['blockchain']}")
            lines.append("")
        lines.append("Powered by DataBuddy-AI Whale Alerts")
        return "\n".join(lines).strip()

    def get_recent_whales(self, limit: int = 5) -> List[Dict[str, Any]]:
        return self.recent_whale_transactions[:limit]
