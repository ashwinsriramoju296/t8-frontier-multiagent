#!/usr/bin/env python3
"""Fetch the three real day 9 datasets and record provenance. Stdlib only.
Usage:  python3 fetch_d09.py
Writes: data/d09/power_kuwait.json, data/d09/ai4i2020.csv,
        data/d09/cleveland.data, data/d09/provenance.json
"""
import csv
import io
import json
import os
import time
import urllib.request
import zipfile
from datetime import datetime, timezone
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "data", "d09")
POWER_URL = ("https://power.larc.nasa.gov/api/temporal/daily/point"
             "?parameters=T2M,RH2M,WS2M,PRECTOTCORR,ALLSKY_SFC_SW_DWN"
             "&community=RE&longitude=48.0838&latitude=29.0769"
             "&start=20261101&end=20261226&format=JSON")
AI4I_URL = ("https://archive.ics.uci.edu/static/public/601/"
            "ai4i+2020+predictive+maintenance+dataset.zip")
CLEVE_URL = ("https://archive.ics.uci.edu/ml/machine-learning-databases/"
             "heart-disease/processed.cleveland.data")
def get(url, attempts=4):
    last = None
    for i in range(attempts):
        req = urllib.request.Request(url, headers={"User-Agent": "t8-d09/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as exc:  # noqa: BLE001 - retry any transport error
            last = exc
            time.sleep(1.5 * (i + 1))
    raise RuntimeError("fetch failed %s: %s" % (url, last))
def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
def write(name, data):
    path = os.path.join(OUT, name)
    with open(path, "wb") as fh:
        fh.write(data)
    return path
def main():
    os.makedirs(OUT, exist_ok=True)
    prov = {"day": 9, "date": "2026-12-27", "datasets": {}}
    power = json.loads(get(POWER_URL))
    days = power["properties"]["parameter"]
    write("power_kuwait.json", json.dumps(power, indent=0).encode())
    prov["datasets"]["power"] = {
        "name": "NASA POWER API, daily point data (MERRA-2 based)",
        "licence": "NASA open data, public domain, no restrictions",
        "url": POWER_URL, "rows": len(days["T2M"]),
        "site": "Ahmadi tank farm, Kuwait (29.0769N, 48.0838E)",
        "pulled_utc": stamp(),
    }
    zbytes = get(AI4I_URL)
    with zipfile.ZipFile(io.BytesIO(zbytes)) as z:
        inner = [n for n in z.namelist() if n.endswith(".csv")][0]
        csv_bytes = z.read(inner)
    write("ai4i2020.csv", csv_bytes)
    rows = list(csv.DictReader(io.StringIO(csv_bytes.decode("utf-8-sig"))))
    prov["datasets"]["ai4i"] = {
        "name": "AI4I 2020 Predictive Maintenance Dataset (UCI ID 601)",
        "licence": "CC BY 4.0 (UCI Machine Learning Repository)",
        "url": AI4I_URL, "rows": len(rows), "inner_file": inner,
        "pulled_utc": stamp(),
    }
    cleve = get(CLEVE_URL).decode()
    write("cleveland.data", cleve.encode())
    prov["datasets"]["cleveland"] = {
        "name": "UCI Heart Disease, Cleveland processed (ID 45)",
        "licence": "CC BY 4.0 (UCI Machine Learning Repository)",
        "url": CLEVE_URL, "rows": len([r for r in cleve.splitlines() if r.strip()]),
        "pulled_utc": stamp(),
    }
    with open(os.path.join(OUT, "provenance.json"), "w") as fh:
        json.dump(prov, fh, indent=1)
    print(json.dumps(prov, indent=1))
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
