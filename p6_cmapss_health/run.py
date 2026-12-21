from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from p6_cmapss_health.health import load, report  # noqa: E402


def main() -> dict:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(root, "data", "cmapss_health.csv")
    out = report(path)
    os.makedirs(os.path.join(root, "reports"), exist_ok=True)
    with open(os.path.join(root, "reports", "p6_report.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    return out


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: r[k] for k in ("engines_total", "critical_count", "warning_count", "healthy_count")}, indent=2))