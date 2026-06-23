import csv
from pathlib import Path
from typing import Dict, Iterable, List

from config import CSV_FILE, CSV_HEADERS
from utils import ensure_file


class CSVLogger:
    def __init__(self, path: Path = CSV_FILE) -> None:
        self.path = Path(path)
        ensure_file(self.path, header=CSV_HEADERS)

    def _read_existing_keys(self) -> set:
        existing = set()
        with self.path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                key = (row.get("timestamp"), row.get("title"), row.get("volume"))
                existing.add(key)
        return existing

    def append_rows(self, rows: Iterable[Dict[str, str]]) -> int:
        existing_keys = self._read_existing_keys()
        new_rows: List[Dict[str, str]] = []
        for row in rows:
            key = (row.get("timestamp"), row.get("title"), row.get("volume"))
            if key not in existing_keys:
                new_rows.append(row)
                existing_keys.add(key)

        if not new_rows:
            return 0

        with self.path.open("a", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_HEADERS)
            for row in new_rows:
                writer.writerow(row)

        return len(new_rows)
