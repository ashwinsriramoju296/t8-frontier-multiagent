"""P2 HEATDECK-BH: Bahrain daily ground-ops weather windows."""
import json

RULES = [
    {"code": "HEAT", "field": "temperature_2m_max", "op": ">=", "value": 35.0,
     "points": 3, "danger": "tarmac and apron crews lose safe work time above 35 C"},
    {"code": "WIND", "field": "wind_speed_10m_max", "op": ">=", "value": 25.0,
     "points": 2, "danger": "high wind slows or stops baggage and light-aircraft handling"},
    {"code": "RAIN", "field": "precipitation_sum", "op": ">=", "value": 5.0,
     "points": 2, "danger": "standing water and reduced apron visibility above 5 mm"},
]
MAX_POINTS = 7


def load(path):
    d = json.load(open(path))["daily"]
    return [{"date": d["time"][i], "temperature_2m_max": d["temperature_2m_max"][i],
             "temperature_2m_min": d["temperature_2m_min"][i],
             "precipitation_sum": d["precipitation_sum"][i],
             "wind_speed_10m_max": d["wind_speed_10m_max"][i]}
            for i in range(len(d["time"]))]


def score_day(row):
    fired, points, missing = [], 0, False
    for r in RULES:
        v = row.get(r["field"])
        if v is None:
            missing = True
            continue
        if v >= r["value"]:
            fired.append(r["code"])
            points += r["points"]
    return {"points": points, "fired": fired, "missing": missing}


def state(points):
    if points >= 5:
        return "ALERT"
    if points >= 2:
        return "WATCH"
    return "CLEAR"


def evaluate(rows):
    valid = []
    for row in rows:
        s = score_day(row)
        if not s["missing"]:
            valid.append((row, s))
    if len(valid) < 5:
        return {"decision": "INSUFFICIENT_FEED", "valid_days": len(valid),
                "missing_days": len(rows) - len(valid), "peak": None}
    peak_row, peak_s = max(valid, key=lambda t: (t[1]["points"], t[0]["date"]))
    counts = {r["code"]: sum(1 for _, s in valid if r["code"] in s["fired"]) for r in RULES}
    last = valid[-1]
    return {
        "days": len(rows), "valid_days": len(valid), "missing_days": len(rows) - len(valid),
        "peak_date": peak_row["date"], "peak_points": peak_s["points"],
        "peak_fired": peak_s["fired"], "peak_state": state(peak_s["points"]),
        "peak_tmax": peak_row["temperature_2m_max"],
        "peak_wind": peak_row["wind_speed_10m_max"],
        "peak_rain": peak_row["precipitation_sum"], "hazard_days": counts,
        "any_hazard_days": sum(1 for _, s in valid if s["fired"]),
        "last_date": last[0]["date"], "last_points": last[1]["points"],
        "last_state": state(last[1]["points"]),
        "mean_tmax": round(sum(r["temperature_2m_max"] for r, _ in valid) / len(valid), 2),
        "max_range": round(max(r["temperature_2m_max"] - r["temperature_2m_min"]
                               for r, _ in valid), 2)}
