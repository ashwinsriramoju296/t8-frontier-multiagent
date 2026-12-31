import json, urllib.request

POWER = ("https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,RH2M,PRECTOTCORR,"
         "ALLSKY_SFC_SW_DWN&community=RE&longitude=50.58&latitude=26.22&start=20261218&end=20261230&format=JSON")
WB = "https://api.worldbank.org/v2/country/KWT/indicator/ER.H2O.FWTL.K3?format=json&per_page=10&date=2015:2024"


def fetch(url):
    err = None
    for _ in range(2):  # retry once
        try:
            with urllib.request.urlopen(url, timeout=25) as r:
                return json.loads(r.read().decode()), None
        except Exception as e:
            err = str(e)
    return None, err


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def load():
    p, perr = fetch(POWER)
    w, werr = fetch(WB)
    par = p["properties"]["parameter"] if p else {}
    clean = lambda k: {d: v for d, v in par.get(k, {}).items() if v != -999.0}
    t2m, rh, pr, sw = clean("T2M"), clean("RH2M"), clean("PRECTOTCORR"), clean("ALLSKY_SFC_SW_DWN")
    mean = lambda d: round(sum(d.values()) / len(d), 3) if d else None
    wb_val, wb_year = None, None
    if w and len(w) > 1:
        for row in w[1]:
            if row.get("value") is not None:
                wb_val, wb_year = row["value"], row["date"]
                break
    m = {"t2m_mean_c": mean(t2m), "rh_mean_pct": mean(rh),
         "rain_total_mm": round(sum(pr.values()), 3) if pr else None,
         "solar_mean_kwh_m2": mean(sw), "valid_days": len(t2m),
         "fill_days_dropped": len(par.get("T2M", {})) - len(t2m),
         "latest_day": max(t2m) if t2m else None,
         "wb_freshwater_withdrawal_bn_m3": wb_val, "wb_year": wb_year,
         "errors": [e for e in (perr, werr) if e], "ok": bool(t2m and rh and sw)}
    if m["ok"]:
        m["risk_score_0_100"] = round(
            (0.35 * clamp((m["rh_mean_pct"] - 50) / 35, 0, 1)
             + 0.25 * clamp((m["t2m_mean_c"] - 12) / 18, 0, 1)
             + 0.20 * clamp((m["solar_mean_kwh_m2"] - 2) / 3, 0, 1)
             + 0.20 * (1 - clamp((m["rain_total_mm"] or 0) / 5, 0, 1))) * 100, 1)
        s = m["risk_score_0_100"]
        m["band"] = "LOW" if s < 35 else ("WATCH" if s < 65 else "HIGH")
    return m
