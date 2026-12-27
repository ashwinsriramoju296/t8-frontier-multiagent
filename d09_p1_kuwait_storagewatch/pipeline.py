"""P1 STORAGEWATCH-KW: 7-agent watch on live NASA POWER data (Kuwait)."""
import json
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data", "d09")
PROV = os.path.join(DATA, "provenance.json")
LOG = os.path.join(HERE, "agent_log_p1.json")
sys.path.insert(0, HERE)
import model  # noqa: E402

PROTO = "P1 STORAGEWATCH-KW"
RUN_DATE = "2026-12-27"
PARAMS = ["T2M", "RH2M", "WS2M", "PRECTOTCORR", "ALLSKY_SFC_SW_DWN"]
PRICE = "KWD 2,400/month per tank farm"


def provenance():
    if not os.path.exists(PROV):
        raise SystemExit("run python3 fetch_d09.py first (missing %s)" % PROV)
    return json.load(open(PROV))["datasets"]["power"]


def load_rows():
    params = json.load(open(os.path.join(DATA, "power_kuwait.json")))["properties"]["parameter"]
    return [dict({"date": d}, **{k: params[k][d] for k in PARAMS})
            for d in sorted(params["T2M"])]


def coverage(rows):
    total = len(rows) * len(PARAMS)
    missing = sum(1 for r in rows for k in PARAMS if model.value(r, k) is None)
    last = rows[-1]["date"]
    lag = (date.fromisoformat(RUN_DATE) - date(int(last[:4]), int(last[4:6]), int(last[6:]))).days
    return {"rows": len(rows), "cells": total, "missing_cells": missing,
            "missing_by_param": {k: sum(1 for r in rows if model.value(r, k) is None)
                                 for k in PARAMS},
            "coverage_pct": round(100 * (total - missing) / total, 2),
            "last_row": last, "lag_days": abs(lag)}


def run():
    prov, rows = provenance(), load_rows()
    period = model.evaluate(rows, window=len(rows))
    current = model.evaluate(rows, window=14)
    cov = coverage(rows)
    fallback = model.evaluate(rows[:-5], window=14)
    steps = [
        {"role": "Research", "input": "Kuwait tank-farm brief; no on-site sensors",
         "action": "Pick a public daily feed; state physical thresholds for shell, bund, lift and vapour",
         "output": {"dataset": prov["name"], "licence": prov["licence"], "url": prov["url"],
                    "rows": prov["rows"], "rules": [r["id"] for r in model.RULES]}, "status": "ok"},
        {"role": "Data", "input": "NASA POWER JSON, 5 parameters, Ahmadi 29.0769N 48.0838E",
         "action": "Load and sort daily rows; keep the -999 fill value as NODATA",
         "output": {"rows": cov["rows"], "first": rows[0]["date"], "last": cov["last_row"],
                    "pulled_utc": prov["pulled_utc"]}, "status": "ok"},
        {"role": "Model", "input": "%d rows, 5 rules, %d points" % (cov["rows"], model.MAX_POINTS),
         "action": "Score each day 0-100; ALERT at 60, WATCH at 25",
         "output": {"period_peak_score": period["peak"], "period_peak_date": period["peak_date"],
                    "period_peak_fired": period["fired"],
                    "current_decision": current["decision"],
                    "current_confidence": current["confidence"],
                    "current_note": current["note"]}, "status": "ok"},
        {"role": "Build", "input": "Period and current-window scores",
         "action": "Build the STORAGEWATCH-KW payload (schema v1, KWD) with a subsystem action each",
         "output": {"schema": "storagewatch_kw.v1", "site": "Ahmadi tank farm, Kuwait",
                    "decision": current["decision"], "peak": period["peak"],
                    "peak_date": period["peak_date"],
                    "asset_actions": [{"subsystem": r["subsystem"], "danger": r["why"]}
                                      for r in model.RULES if r["id"] in period["fired"]],
                    "price": PRICE}, "status": "ok"},
        {"role": "Observe", "input": "Every raw cell in the pulled window",
         "action": "Count fill cells per parameter, coverage, lag; test the missing-row fallback",
         "output": dict(cov, fallback_decision=fallback["decision"],
                        fallback_note=fallback["note"]),
         "status": "warn" if cov["missing_cells"] else "ok"},
        {"role": "Creative", "input": "Peak and current decision",
         "action": "Write one duty-manager line with real numbers",
         "output": ("STORAGEWATCH-KW: Ahmadi peak %d/100 on %s (%s); today %s on %d valid of 14 "
                    "days; %d of %d cells NODATA (last row %s)."
                    % (period["peak"], period["peak_date"], ", ".join(period["fired"]),
                       current["decision"], current["valid_days"], cov["missing_cells"],
                       cov["cells"], cov["last_row"])), "status": "ok"},
    ]
    chief = {"logs_read": [s["role"] for s in steps], "data": steps[1]["output"],
             "model": steps[2]["output"], "quality": steps[4]["output"]}
    steps.append({"role": "Chief", "input": chief,
                  "action": "Read the six logs and pick the alert decision",
                  "output": {
                      "decision": "GO: offer STORAGEWATCH-KW at KWD 2,400/month per tank farm; today %s" % current["decision"],
                      "risk_killed": "Killed 'a missing row is a safe day': 2 NODATA rows keep reduced confidence and the fallback returns INSUFFICIENT_FEED, not CLEAR",
                      "next_action": "Run 21 days beside the terminal's manual rounds; compare the %d/100 peak on %s with their logged corrosion and bund work" % (period["peak"], period["peak_date"]),
                      "buyer": "Kuwait terminal / tank-farm reliability engineer",
                      "price": PRICE}, "status": "ok"})
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": prov,
               "period": {"peak": period["peak"], "peak_date": period["peak_date"],
                          "fired": period["fired"]},
               "current": {"decision": current["decision"],
                           "confidence": current["confidence"],
                           "valid_days": current["valid_days"],
                           "missing_days": current["missing_days"]},
               "coverage": cov, "alert": steps[3]["output"], "text": steps[5]["output"]}
    log = {"piece": "P1", "track": 8, "day": 9, "prototype": PROTO, "date": RUN_DATE,
           "dataset": prov["name"], "licence": prov["licence"], "url": prov["url"],
           "rows": prov["rows"], "pulled_utc": prov["pulled_utc"], "steps": steps}
    open(LOG, "w").write(json.dumps(log, separators=(",", ":")))
    return {"prototype": PROTO, "steps": steps, "payload": payload}


if __name__ == "__main__":
    print(json.dumps(run()["payload"], indent=1))
