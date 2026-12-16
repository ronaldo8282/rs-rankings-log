#!/usr/bin/env python3
"""Fetch Fred's RS rankings CSV and store a dated snapshot.

Source: https://github.com/Fred6725/rs-log (public), output/rs_stocks.csv
Snapshots: data/YYYY-MM-DD.csv (date = Fred's "RS Ratings update" date when
available, else today in HKT) and data/latest.csv.
No-op (exit 0, no writes) when content is unchanged from data/latest.csv.
Exit non-zero on fetch/validation failure so the workflow run shows red.
"""
import csv
import hashlib
import io
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

CSV_URL = "https://raw.githubusercontent.com/Fred6725/rs-log/main/output/rs_stocks.csv"
COMMITS_URL = "https://api.github.com/repos/Fred6725/rs-log/commits?per_page=1"
REQUIRED_COLUMNS = {"Rank", "Ticker", "Percentile", "Price", "MarketCap"}
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def fetch(url: str) -> bytes:
    headers = {"User-Agent": "rs-rankings-log"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def fred_update_date() -> str | None:
    try:
        commits = json.loads(fetch(COMMITS_URL))
        message = commits[0]["commit"]["message"]
        m = re.search(r"(\d{4}-\d{2}-\d{2})", message)
        return m.group(1) if m else None
    except Exception as e:  # date is best-effort; content still saved
        print(f"warning: could not read Fred commit date: {e}", file=sys.stderr)
        return None


def main() -> int:
    try:
        raw = fetch(CSV_URL)
    except Exception as e:
        print(f"error: fetch failed: {e}", file=sys.stderr)
        return 1
    if not raw.strip():
        print("error: empty CSV", file=sys.stderr)
        return 1

    text = raw.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    columns = {c.strip() for c in (reader.fieldnames or [])}
    missing = REQUIRED_COLUMNS - columns
    if missing:
        print(f"error: missing columns {missing}; got {sorted(columns)}", file=sys.stderr)
        return 1
    rows = sum(1 for _ in reader)
    if rows < 1000:
        print(f"error: only {rows} rows, refusing to snapshot", file=sys.stderr)
        return 1

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    latest = DATA_DIR / "latest.csv"
    new_hash = hashlib.sha256(raw).hexdigest()
    if latest.exists() and hashlib.sha256(latest.read_bytes()).hexdigest() == new_hash:
        print("unchanged since last snapshot; nothing to do")
        return 0

    hkt_today = (datetime.now(timezone.utc) + timedelta(hours=8)).strftime("%Y-%m-%d")
    date = fred_update_date() or hkt_today
    snapshot = DATA_DIR / f"{date}.csv"
    snapshot.write_bytes(raw)
    latest.write_bytes(raw)
    print(f"saved {snapshot.name} + latest.csv ({rows} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
