from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from p5_firms_water.risk import load, report  # noqa: E402


def main() -> dict:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(root, "data", "firms_eu.csv")
    out = report(path)
    os.makedirs(os.path.join(root, "reports"), exist_ok=True)
    with open(os.path.join(root, "reports", "p5_report.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    return out


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: r[k] for k in ("hotspots_total", "hotspots_nearby", "risk_level")}, indent=2))