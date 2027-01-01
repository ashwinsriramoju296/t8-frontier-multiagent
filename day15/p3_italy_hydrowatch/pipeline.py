import json, urllib.request

URL = "https://api.worldbank.org/v2/country/ITA/indicator/ER.H2O.INTR.PC?format=json&per_page=20&date=2010:2025"


def fetch(url):
    err = None
    for _ in range(2):
        try:
            with urllib.request.urlopen(url, timeout=25) as r:
                return json.loads(r.read().decode()), None
        except Exception as e:
            err = str(e)
    return None, err


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def parse(payload):
    if not payload or len(payload) < 2 or not payload[1]:
        return []
    rows = [(r["date"], round(r["value"], 2)) for r in payload[1] if r.get("value") is not None]
    return sorted(rows)


def score(rows):
    if len(rows) < 2:
        return {"ok": False}
    (y0, v0), (y1, v1) = rows[-2], rows[-1]
    s = round(clamp((4000 - v1) / 2500, 0, 1) * 100, 1)
    band = "LOW" if s < 40 else ("WATCH" if s < 70 else "HIGH")
    return {"ok": True, "latest_year": y1, "latest_m3_per_capita": v1,
            "prev_year": y0, "prev_m3_per_capita": v0,
            "change_pct": round((v1 - v0) / v0 * 100, 2),
            "stress_score_0_100": s, "band": band, "valid_years": len(rows)}


def load():
    p, err = fetch(URL)
    if not p:
        return {"ok": False, "errors": [err]}
    m = score(parse(p))
    m["errors"] = []
    return m
