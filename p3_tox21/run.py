"""P3 runner: Tox21 hazard screen, one endpoint at a time. Writes
reports/p3_report.json. Endpoint is selected by held-out AUROC.
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from p3_tox21.tox import load, evaluation, ENDPOINTS  # noqa: E402


def main() -> dict:
    rows = load(os.path.join(ROOT, "data", "tox21.csv"))
    results = [evaluation(rows, ep) for ep in ENDPOINTS[:6]]
    usable = [r for r in results if r["positives"] >= 50]
    usable.sort(key=lambda r: r["auroc"], reverse=True)
    out = {
        "piece": "P3",
        "dataset": "Tox21 (DeepChem dc.molnet.load_tox21()), inventory #17",
        "n_molecules": len(rows),
        "endpoints_tested": len(results),
        "best_endpoint": usable[0] if usable else None,
        "all": results,
        "pass": bool(usable and usable[0]["auroc"] >= 0.70),
    }
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "p3_report.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    return out


if __name__ == "__main__":
    r = main()
    print(json.dumps(r["best_endpoint"], indent=2))
