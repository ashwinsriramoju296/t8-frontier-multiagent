"""Triage rules on the real AI4I 2020 sensor table (stdlib only).

Physics used (stated, not fitted):
- HDF: process-air delta below 8.6 K at low speed loses heat dissipation.
- PWF: shaft power outside 3.5-9 kW.
- OSF: wear x torque above the type strain limit (L 12000, M 11000, H 9000).
- TWF: tool wear at or above 200 min.
- RNF: random, no rule.
"""
import csv

STRAIN_LIMIT = {"L": 12000.0, "M": 11000.0, "H": 9000.0}
MODE_ACTIONS = {
    "TWF": "tool change before next shift",
    "HDF": "check coolant flow and fan, reduce speed",
    "PWF": "check drive and load, inspect coupling",
    "OSF": "reduce torque or change tool, overstrain",
    "RNF": "no rule; inspect on next window",
}


def power_w(row):
    return 2.0 * 3.141592653589793 * float(row["Rotational speed [rpm]"]) * \
        float(row["Torque [Nm]"]) / 60.0


def margins(row):
    air = float(row["Air temperature [K]"])
    proc = float(row["Process temperature [K]"])
    rpm = float(row["Rotational speed [rpm]"])
    torque = float(row["Torque [Nm]"])
    wear = float(row["Tool wear [min]"])
    kind = row["Type"] if row["Type"] in STRAIN_LIMIT else "M"
    delta, pw = proc - air, power_w(row)
    out = {}
    out["HDF"] = max(0.0, min(1.0, (8.6 - delta) / 2.0)) * (1.0 if rpm < 1380 else 0.4)
    out["PWF"] = max(0.0, min(1.0, (3500.0 - pw) / 1500.0, (pw - 9000.0) / 2000.0))
    strain = wear * torque
    out["OSF"] = max(0.0, min(1.0, (strain - STRAIN_LIMIT[kind]) /
                               (0.35 * STRAIN_LIMIT[kind]) + 0.35))
    out["TWF"] = max(0.0, min(1.0, (wear - 180.0) / 40.0))
    return out


def score_row(row):
    m = margins(row)
    mode = max(m, key=m.get)
    sc = round(100 * max(m.values()))
    pr = "P1" if sc >= 70 else "P2" if sc >= 45 else "P3" if sc >= 20 else "P4"
    return {"uid": int(row["UDI"]), "product": row["Product ID"], "type": row["Type"],
            "score": sc, "priority": pr, "mode": mode, "action": MODE_ACTIONS[mode],
            "margins": {k: round(v, 3) for k, v in m.items()},
            "actual_failure": int(row["Machine failure"]),
            "actual_mode": next((k for k in ("TWF", "HDF", "PWF", "OSF", "RNF")
                                 if row.get(k) == "1"), None)}


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def worklist(rows, limit=None, priority=None):
    scored = sorted((score_row(r) for r in rows), key=lambda r: (-r["score"], r["uid"]))
    if priority:
        scored = [r for r in scored if r["priority"] == priority]
    return scored[:limit] if limit else scored


def bands(scored):
    out = {}
    for p in ("P1", "P2", "P3", "P4"):
        rows = [r for r in scored if r["priority"] == p]
        fails = sum(r["actual_failure"] for r in rows)
        out[p] = {"rows": len(rows), "failures": fails,
                  "failure_rate_pct": round(100.0 * fails / len(rows), 2) if rows else 0.0}
    return out


def lift(scored, priority="P1"):
    base = sum(r["actual_failure"] for r in scored) / len(scored)
    p1 = [r for r in scored if r["priority"] == priority]
    rate = sum(r["actual_failure"] for r in p1) / len(p1) if p1 else 0.0
    return round(rate / base, 2) if base else 0.0
