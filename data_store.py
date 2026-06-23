import csv
import json
from pathlib import Path
from typing import Dict, Iterable, List

from config import ANALYTICS_FILE, ANALYTICS_HEADERS, SIGNAL_FILE, SIGNAL_HEADERS
from utils import ensure_file


class SignalStore:
    def __init__(self, path: Path = SIGNAL_FILE) -> None:
        self.path = Path(path)
        ensure_file(self.path, header=SIGNAL_HEADERS)

    def _read_existing_keys(self) -> set:
        existing = set()
        with self.path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                key = (
                    row.get("timestamp", ""),
                    row.get("title", ""),
                    row.get("signal_type", ""),
                    row.get("source", ""),
                )
                existing.add(key)
        return existing

    def append_signals(self, rows: Iterable[Dict[str, str]]) -> int:
        existing_keys = self._read_existing_keys()
        new_rows: List[Dict[str, str]] = []

        for row in rows:
            key = (
                row.get("timestamp", ""),
                row.get("title", ""),
                row.get("signal_type", ""),
                row.get("source", ""),
            )
            if key not in existing_keys:
                formatted = {**row}
                if "reason" in formatted and isinstance(formatted["reason"], (dict, list)):
                    formatted["reason"] = json.dumps(formatted["reason"], ensure_ascii=False)
                new_rows.append(formatted)
                existing_keys.add(key)

        if not new_rows:
            return 0

        with self.path.open("a", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=SIGNAL_HEADERS)
            for row in new_rows:
                writer.writerow(row)

        return len(new_rows)

    def read_signals(self) -> List[Dict[str, str]]:
        signals: List[Dict[str, str]] = []
        with self.path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                signals.append(row)
        return signals


class AnalyticsStore:
    def __init__(self, path: Path = ANALYTICS_FILE) -> None:
        self.path = Path(path)
        ensure_file(self.path, header=ANALYTICS_HEADERS)

    def _read_existing_keys(self) -> set:
        existing = set()
        with self.path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                key = (row.get("timestamp", ""), row.get("metric", ""))
                existing.add(key)
        return existing

    def append_rows(self, rows: Iterable[Dict[str, str]]) -> int:
        existing_keys = self._read_existing_keys()
        new_rows: List[Dict[str, str]] = []

        for row in rows:
            key = (row.get("timestamp", ""), row.get("metric", ""))
            if key not in existing_keys:
                formatted = {**row}
                if "details" in formatted and isinstance(formatted["details"], (dict, list)):
                    formatted["details"] = json.dumps(formatted["details"], ensure_ascii=False)
                new_rows.append(formatted)
                existing_keys.add(key)

        if not new_rows:
            return 0

        with self.path.open("a", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=ANALYTICS_HEADERS)
            for row in new_rows:
                writer.writerow(row)

        return len(new_rows)

    def read_analytics(self) -> List[Dict[str, str]]:
        analytics: List[Dict[str, str]] = []
        with self.path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                analytics.append(row)
        return analytics
