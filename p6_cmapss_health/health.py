"""P6 (Track 8) - Kuwait aviation component health board from C-MAPSS.

Source data: NASA C-MAPSS (inventory #4), FD001 test engines + RUL.
Cached real sample: data/cmapss_health.csv (100 engines).
Pure stdlib.
"""
from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass, asdict

CRITICAL_THRESHOLD = 0.20  # remaining life ratio below this -> critical


def load(path="data/cmapss_health.csv"):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        out.append({
            "engine_id": int(r["engine_id"]),
            "cycles_observed": int(r["cycles_observed"]),
            "rul": int(r["rul"]),
            "total_life": int(r["total_life"]),
            "remaining_life_ratio": float(r["remaining_life_ratio"]),
        })
    return out


def health_board(rows, critical_threshold=CRITICAL_THRESHOLD):
    ranked = sorted(rows, key=lambda r: r["remaining_life_ratio"])
    critical = [r for r in ranked if r["remaining_life_ratio"] < critical_threshold]
    warning = [r for r in ranked if critical_threshold <= r["remaining_life_ratio"] < 0.40]
    healthy = [r for r in ranked if r["remaining_life_ratio"] >= 0.40]
    return {
        "piece": "P6",
        "dataset": "NASA C-MAPSS (inventory #4), FD001",
        "client": "Kuwait aviation (archetype)",
        "engines_total": len(rows),
        "critical_count": len(critical),
        "warning_count": len(warning),
        "healthy_count": len(healthy),
        "critical_threshold": critical_threshold,
        "most_critical": ranked[0] if ranked else None,
        "board": [asdict(r) if False else r for r in ranked[:10]],
    }


def report(path="data/cmapss_health.csv", critical_threshold=CRITICAL_THRESHOLD):
    rows = load(path)
    return health_board(rows, critical_threshold)


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "data/cmapss_health.csv"
    print(json.dumps(report(path), indent=2))