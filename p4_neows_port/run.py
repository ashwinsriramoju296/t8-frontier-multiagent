from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from p4_neows_port.screening import load_feed, report  # noqa: E402


def main() -> dict:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    feed = load_feed(os.path.join(root, "data", "neows_feed_p4.json"))
    out = report(feed)
    os.makedirs(os.path.join(root, "reports"), exist_ok=True)
    with open(os.path.join(root, "reports", "p4_report.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    return out


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: r[k] for k in ("approaches_scored", "actions", "port_risk_level")}, indent=2))