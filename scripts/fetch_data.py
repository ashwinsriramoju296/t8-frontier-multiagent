"""Fetches the three real datasets used by this repo. Standard library only.

Usage:  python3 scripts/fetch_data.py
Then:   python3 -m unittest discover -s tests -t .
"""
from __future__ import annotations

import gzip
import os
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

MITDB = "https://physionet.org/files/mitdb/1.0.0/"
FILES = {
    "neows_feed.json": "https://api.nasa.gov/neo/rest/v1/feed"
                       "?start_date=2026-12-20&end_date=2026-12-21&api_key=DEMO_KEY",
    "100.hea": MITDB + "100.hea",
    "100.dat": MITDB + "100.dat",
    "100.atr": MITDB + "100.atr",
}
TOX21_GZ = "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz"


def get(url: str, attempts: int = 4) -> bytes:
    """GET with retry: PhysioNet answered HTTP 502 once during the first run."""
    last: Exception | None = None
    for i in range(attempts):
        req = urllib.request.Request(url, headers={"User-Agent": "t8-frontier/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return resp.read()
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
            last = exc
            time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"could not fetch {url}: {last}")


def main() -> int:
    os.makedirs(DATA, exist_ok=True)
    for name, url in FILES.items():
        path = os.path.join(DATA, name)
        if os.path.exists(path) and os.path.getsize(path) > 0:
            print("skip", name)
            continue
        print("fetch", url)
        with open(path, "wb") as fh:
            fh.write(get(url))
    csv_path = os.path.join(DATA, "tox21.csv")
    if not os.path.exists(csv_path):
        print("fetch", TOX21_GZ)
        with open(csv_path, "wb") as fh:
            fh.write(gzip.decompress(get(TOX21_GZ)))
    else:
        print("skip tox21.csv")
    print("done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
