import csv
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import LOG_FILE, REQUEST_TIMEOUT


def get_timestamp(fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    return datetime.now().strftime(fmt)


def format_volume(value: Any) -> str:
    volume = parse_float(value)
    return f"${volume:,.2f}"


def parse_float(value: Any, default: float = 0.0) -> float:
    try:
        text = str(value).replace(",", "").strip()
        return float(text)
    except (ValueError, TypeError):
        return default


def safe_request(
    url: str,
    method: str = "GET",
    params: Optional[Mapping[str, Any]] = None,
    json: Optional[Mapping[str, Any]] = None,
    headers: Optional[Mapping[str, str]] = None,
    timeout: int = REQUEST_TIMEOUT,
    verify: bool = True,
) -> requests.Response:
    session = requests.Session()
    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 502, 503, 504],
        allowed_methods=frozenset(["HEAD", "GET", "OPTIONS"]),
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    try:
        response = session.request(
            method=method,
            url=url,
            params=params,
            json=json,
            headers=headers,
            timeout=timeout,
            verify=verify,
        )
        response.raise_for_status()
        return response
    except requests.RequestException as exc:
        raise RuntimeError(f"Network error when requesting {url}: {exc}") from exc


def ensure_file(path: Path, header: Optional[Iterable[str]] = None) -> None:
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        if header:
            with path.open("w", encoding="utf-8", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(list(header))
        else:
            path.touch()


def append_text_log(message: str, log_file: Path = LOG_FILE) -> None:
    log_file = Path(log_file)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with log_file.open("a", encoding="utf-8") as file:
        file.write(message.rstrip() + "\n\n")
