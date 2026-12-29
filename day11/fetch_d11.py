#!/usr/bin/env python3
"""Fetch the three real day 11 datasets and record provenance. Stdlib only.
Usage:  python3 day11/fetch_d11.py
Writes: data/d11/ev_cycles.csv, data/d11/sepsis_setA/p000001.psv..p000060.psv,
        data/d11/cmapss/{train,test,RUL}_FD001.txt, data/d11/provenance.json
"""
import csv
import glob
import io
import json
import os
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "d11")
MATR_CANON = "https://data.matr.io/1/projects/5c48dd2bc625d700019f3204"
MATR_CSV = "https://data.matr.io/1/projects/5c48dd2bc625d700019f3204/batches.csv"
EV_URL = ("https://huggingface.co/datasets/fryabcfry/severson-2019-processed/"
          "resolve/main/metadata/severson_processed_metadata.zip?download=true")
SEP_BASE = ("https://physionet.org/files/challenge-2019/1.0.0/"
            "training/training_setA/")
SEP_N = 60
NASA_URL = "https://data.nasa.gov/docs/legacy/CMAPSSData.zip"


def get(url, attempts=4):
    last = None
    for i in range(attempts):
        req = urllib.request.Request(url, headers={"User-Agent": "t8-d11/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read(), r.headers.get("Content-Type", "")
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


def fetch_ev():
    """Canonical data.matr.io first, then the processed mirror of the same data."""
    canonical_error = None
    try:
        raw, ctype = get(MATR_CSV, attempts=2)
        head = raw[:80].decode("utf-8", "replace").strip().replace("\n", " ")
        if "html" in ctype.lower() or head.lower().startswith("<!doctype"):
            canonical_error = (
                "data.matr.io canonical URL %s returned HTTP 200 %s, %d bytes, "
                "HTML landing page (no CSV rows); raw .mat batches are 1.7-3.2 GB "
                "HDF5, so this fetch uses the processed mirror of the same "
                "Severson et al. dataset" % (MATR_CSV, ctype or "text/html", len(raw)))
    except Exception as exc:  # noqa: BLE001
        canonical_error = "data.matr.io canonical URL %s failed: %s" % (MATR_CSV, exc)
    print("ev canonical:", canonical_error)
    raw, _ = get(EV_URL)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        cells = [json.loads(l) for l in z.read("cells.jsonl").decode().splitlines() if l.strip()]
        cyc_lines = z.read("cycles.jsonl").decode().splitlines()
    path = os.path.join(OUT, "ev_cycles.csv")
    rows = 0
    cell_ids = set()
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["cell_id", "cycle", "q_discharge", "soh", "internal_resistance"])
        for line in cyc_lines:
            r = json.loads(line)
            q = r.get("q_discharge")
            if q is None or q <= 0:
                continue
            cell_ids.add(r["cell_id"])
            w.writerow([r["cell_id"], int(r["cycle_index"]), "%.6f" % q,
                        "" if r.get("soh") is None else "%.6f" % r["soh"],
                        "" if r.get("internal_resistance") is None
                        else "%.8f" % r["internal_resistance"]])
            rows += 1
    return {
        "name": ("MIT/Stanford/Toyota EV Battery Life dataset, Severson et al. 2019, "
                 "Data-driven prediction of battery cycle life before capacity degradation, "
                 "processed per-cycle discharge capacity"),
        "licence": ("CC BY 4.0 (Toyota Research Institute data.matr.io; "
                    "Severson et al. 2019, doi:10.1038/s41560-019-0356-8)"),
        "url": MATR_CANON,
        "fetch_url": EV_URL,
        "canonical_error": canonical_error,
        "rows": rows,
        "cells_in_cycles": len(cell_ids),
        "cells_in_catalog": len(cells),
        "pulled_utc": stamp(),
    }


def fetch_sepsis():
    os.makedirs(os.path.join(OUT, "sepsis_setA"), exist_ok=True)
    names = ["p%06d.psv" % i for i in range(1, SEP_N + 1)]

    def one(name):
        raw, _ = get(SEP_BASE + name, attempts=3)
        with open(os.path.join(OUT, "sepsis_setA", name), "wb") as fh:
            fh.write(raw)
        return name

    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(one, names))
    rows = 0
    sepsis_stays = 0
    for path in sorted(glob.glob(os.path.join(OUT, "sepsis_setA", "*.psv"))):
        with open(path) as fh:
            rr = list(csv.DictReader(fh, delimiter="|"))
        rows += len(rr)
        if any(int(float(r["SepsisLabel"])) == 1 for r in rr):
            sepsis_stays += 1
    return {
        "name": ("PhysioNet Computing in Cardiology Challenge 2019, Sepsis Early "
                 "Warning, training set A, first 60 stays p000001-p000060"),
        "licence": "Open Data Commons Attribution License v1.0 (PhysioNet)",
        "url": SEP_BASE,
        "rows": rows,
        "stays": SEP_N,
        "sepsis_stays": sepsis_stays,
        "pulled_utc": stamp(),
    }


def fetch_nasa():
    raw, _ = get(NASA_URL)
    os.makedirs(os.path.join(OUT, "cmapss"), exist_ok=True)
    wanted = ["train_FD001.txt", "test_FD001.txt", "RUL_FD001.txt", "readme.txt"]
    got = {}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for name in wanted:
            data = z.read(name)
            with open(os.path.join(OUT, "cmapss", name), "wb") as fh:
                fh.write(data)
            got[name] = data
    train = [l for l in got["train_FD001.txt"].decode().splitlines() if l.strip()]
    test = [l for l in got["test_FD001.txt"].decode().splitlines() if l.strip()]
    rul = [l for l in got["RUL_FD001.txt"].decode().splitlines() if l.strip()]
    return {
        "name": ("NASA C-MAPSS Turbofan Engine Degradation Simulation, FD001 "
                 "(Saxena et al. 2008), train/test/RUL"),
        "licence": "NASA open data, public domain (CC0)",
        "url": NASA_URL,
        "rows": len(train),
        "train_rows": len(train),
        "test_rows": len(test),
        "test_units": len(rul),
        "pulled_utc": stamp(),
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    prov = {"day": 11, "date": "2026-12-29", "datasets": {}}
    with ThreadPoolExecutor(max_workers=3) as ex:
        jobs = {
            "ev_battery": ex.submit(fetch_ev),
            "sepsis": ex.submit(fetch_sepsis),
            "cmapss": ex.submit(fetch_nasa),
        }
        for key, job in jobs.items():
            prov["datasets"][key] = job.result()
            d = prov["datasets"][key]
            print(key, d.get("rows"), flush=True)
    with open(os.path.join(OUT, "provenance.json"), "w") as fh:
        json.dump(prov, fh, indent=1)


if __name__ == "__main__":
    main()
