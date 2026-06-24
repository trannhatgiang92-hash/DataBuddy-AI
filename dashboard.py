from pathlib import Path
from typing import List

import pandas as pd
import plotly.express as px
import streamlit as st

from analytics import MarketAnalytics
from config import ANALYTICS_FILE, CSV_FILE, LOG_FILE, SIGNAL_FILE


def load_market_history() -> pd.DataFrame:
    csv_path = Path(CSV_FILE)
    if not csv_path.exists():
        return pd.DataFrame(columns=["timestamp", "title", "volume"])

    history = pd.read_csv(csv_path)
    if "timestamp" in history.columns:
        history["timestamp"] = pd.to_datetime(history["timestamp"], errors="coerce")
    return history


def load_signal_history() -> pd.DataFrame:
    signal_path = Path(SIGNAL_FILE)
    if not signal_path.exists():
        return pd.DataFrame(
            columns=[
                "timestamp",
                "title",
                "signal_type",
                "source",
                "sentiment_score",
                "confidence",
                "reason",
                "amount_usd",
                "direction",
                "classification",
                "score",
                "blockchain",
                "from_owner_type",
                "to_owner_type",
            ]
        )

    signals = pd.read_csv(signal_path)
    if "timestamp" in signals.columns:
        signals["timestamp"] = pd.to_datetime(signals["timestamp"], errors="coerce")
    return signals


def load_analytics_history() -> pd.DataFrame:
    analytics_path = Path(ANALYTICS_FILE)
    if not analytics_path.exists():
        return pd.DataFrame(columns=["timestamp", "metric", "value", "details"])

    analytics = pd.read_csv(analytics_path)
    if "timestamp" in analytics.columns:
        analytics["timestamp"] = pd.to_datetime(analytics["timestamp"], errors="coerce")
    return analytics


def load_logs(limit: int = 50) -> List[str]:
    log_path = Path(LOG_FILE)
    if not log_path.exists():
        return []

    with log_path.open("r", encoding="utf-8") as file:
        lines = file.readlines()

    lines = [line.rstrip() for line in lines if line.strip()]
    return lines[-limit:]


def load_whale_alerts(limit: int = 10) -> List[str]:
    signals = load_signal_history()
    if signals.empty or "signal_type" not in signals.columns:
        return []

    whales = signals[signals["signal_type"] == "whale"].sort_values("timestamp", ascending=False)
    formatted: List[str] = []
    for _, row in whales.head(limit).iterrows():
        formatted.append(
            f"{row.get('timestamp', '')} | {row.get('title', '')} | {row.get('direction', '')} | {row.get('classification', '')} | {row.get('amount_usd', '')}"
        )
    return formatted


def render_dashboard() -> None:
    st.set_page_config(page_title="DataBuddy AI", layout="wide")

    st.title("DataBuddy AI Dashboard")
    st.markdown("Monitor Polymarket top markets, history, whale alerts, and logs.")

    history = load_market_history()
    signals = load_signal_history()
    analytics_history = load_analytics_history()
    logs = load_logs()
    whale_alerts = load_whale_alerts()

    if not history.empty:
        latest_timestamp = history["timestamp"].max()
        latest_batch = history[history["timestamp"] == latest_timestamp]
    else:
        latest_batch = pd.DataFrame(columns=history.columns)

    top1_counts = MarketAnalytics.top1_trend(history.to_dict("records")) if not history.empty else []

    col1, col2 = st.columns([2, 1])

    with col1:
        st.header("Top 5 Markets")
        if not latest_batch.empty:
            st.table(latest_batch[["title", "volume"]].rename(columns={"title": "Market", "volume": "Volume"}))
        else:
            st.info("No top markets available yet.")

        if not history.empty:
            st.header("Volume History")
            fig = px.line(
                history,
                x="timestamp",
                y="volume",
                color="title",
                markers=True,
                title="Market Volume History",
            )
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.header("Analytics")
        if not history.empty:
            market_list = history.to_dict("records")
            title, highest_volume = MarketAnalytics.highest_volume(market_list)
            avg_volume = MarketAnalytics.average_volume(market_list)
            st.metric("Highest Volume Market", title)
            st.metric("Highest Volume", f"${highest_volume:,.2f}")
            st.metric("Average Volume", f"${avg_volume:,.2f}")

            if top1_counts:
                st.subheader("Top 1 Market Counts")
                st.write(pd.DataFrame(top1_counts, columns=["Market", "Top 1 Count"]))
        else:
            st.info("Waiting for historical data.")

        st.subheader("Signal Mix")
        if not signals.empty:
            st.write(signals.groupby(["source", "signal_type"]).size().reset_index(name="count"))
        else:
            st.info("No signal data available.")

        st.subheader("Decision Confidence")
        if not analytics_history.empty:
            decision_history = analytics_history[analytics_history["metric"] == "decision_confidence"]
            if not decision_history.empty:
                st.line_chart(decision_history.set_index("timestamp")["value"].astype(float))
            else:
                st.info("Waiting for decision analytics.")
        else:
            st.info("No analytics data available.")

        st.header("Whale Alerts")
        if whale_alerts:
            for alert in whale_alerts:
                st.text(alert)
        else:
            st.info("No whale alerts recorded yet.")

        st.header("Recent Logs")
        for line in logs[-20:]:
            st.text(line)

    st.markdown("---")
    st.caption("Run this app with `streamlit run dashboard.py`")


if __name__ == "__main__":
    render_dashboard()
