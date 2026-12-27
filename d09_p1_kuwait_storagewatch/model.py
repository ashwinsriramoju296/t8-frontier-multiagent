"""Threshold failure-watch rules for a remote Kuwait tank farm (stdlib only).

Every rule is a stated physical threshold. A day whose parameter is the NASA
POWER fill value (-999) is NODATA: it scores nothing and is listed as missing.
"""
FILL = -999.0
RULES = [
    {"id": "SHELL_CORROSION", "param": "RH2M", "op": ">=", "value": 65.0, "weight": 3,
     "subsystem": "tank shell / roof seal",
     "why": "coastal humidity above 65% drives under-coating corrosion"},
    {"id": "BUND_FLOOD", "param": "PRECTOTCORR", "op": ">=", "value": 5.0, "weight": 3,
     "subsystem": "bund / drainage",
     "why": "5 mm in a day can fill a bund and lift a floating roof"},
    {"id": "WIND_LIFT", "param": "WS2M", "op": ">=", "value": 6.5, "weight": 2,
     "subsystem": "flare boom / crane ops",
     "why": "above 6.5 m/s at 2 m stops unsecured lifting"},
    {"id": "THERMAL_CYCLE", "param": "ALLSKY_SFC_SW_DWN", "op": ">=", "value": 3.5, "weight": 1,
     "subsystem": "roof seal",
     "why": "high daily insolation cycles the seal and vent"},
    {"id": "HEAT_SOAK", "param": "T2M", "op": ">=", "value": 30.0, "weight": 2,
     "subsystem": "vapour recovery",
     "why": "air above 30 C raises vapour pressure in the tank"},
]
MAX_POINTS = sum(r["weight"] for r in RULES)  # 11


def value(row, param):
    v = row.get(param)
    if v is None or v <= FILL:
        return None
    return v


def fired(row):
    """Return (points, [rule ids]) for one daily row."""
    out = []
    pts = 0
    for r in RULES:
        v = value(row, r["param"])
        if v is None:
            continue
        if v >= r["value"]:
            out.append(r["id"])
            pts += r["weight"]
    return pts, out


def score(points):
    return min(100, round(100 * points / MAX_POINTS))


def state(score_value):
    if score_value >= 60:
        return "ALERT"
    if score_value >= 25:
        return "WATCH"
    return "CLEAR"


def evaluate(rows, min_valid_days=5, window=14):
    """Score a dated row list; downgrade on missing rows.

    rows: [{"date": "20261101", "T2M": 21.0, ...}] newest last.
    Returns a dict with per-day scores, the alert decision and the fallback.
    """
    recent = rows[-window:]
    days = []
    missing = []
    for row in recent:
        pts, fired_ids = fired(row)
        if all(value(row, r["param"]) is None for r in RULES):
            missing.append(row["date"])
            days.append({"date": row["date"], "score": None, "state": "NODATA",
                         "fired": []})
            continue
        sc = score(pts)
        days.append({"date": row["date"], "score": sc, "state": state(sc),
                     "fired": fired_ids})
    valid = [d for d in days if d["score"] is not None]
    if len(valid) < min_valid_days:
        return {"decision": "INSUFFICIENT_FEED", "confidence": "none",
                "peak": None, "peak_date": None, "days": days,
                "missing_days": missing,
                "note": "fewer than %d valid days in the last %d" % (min_valid_days, window)}
    peak = max(valid, key=lambda d: (d["score"], d["date"]))
    conf = "high" if not missing else "reduced (missing rows)"
    return {"decision": state(peak["score"]), "confidence": conf,
            "peak": peak["score"], "peak_date": peak["date"],
            "fired": peak["fired"], "days": days, "missing_days": missing,
            "valid_days": len(valid), "note": "score on %d valid days of %d" % (len(valid), len(days))}
