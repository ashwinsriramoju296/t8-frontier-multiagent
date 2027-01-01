import json, urllib.request

CELL = "https://api.worldbank.org/v2/country/DEU/indicator/IT.CEL.SETS.P2?format=json&per_page=5&date=2021:2025"
NET = "https://api.worldbank.org/v2/country/DEU/indicator/IT.NET.USER.ZS?format=json&per_page=5&date=2021:2025"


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


def latest(payload):
    if not payload or len(payload) < 2 or not payload[1]:
        return None, None
    for row in payload[1]:
        if row.get("value") is not None:
            return row["date"], round(row["value"], 2)
    return None, None


def score(mobile, internet):
    if mobile is None or internet is None:
        return {"ok": False}
    s = round((0.6 * clamp((mobile - 100) / 50, 0, 1) + 0.4 * clamp((internet - 80) / 20, 0, 1)) * 100, 1)
    band = "LOW" if s < 40 else ("WATCH" if s < 70 else "HIGH")
    return {"ok": True, "mobile_per_100": mobile, "internet_pct": internet,
            "readiness_score_0_100": s, "band": band}


def load():
    c, cerr = fetch(CELL)
    n, nerr = fetch(NET)
    cy, mv = latest(c)
    ny, iv = latest(n)
    m = score(mv, iv)
    m["mobile_year"] = cy
    m["internet_year"] = ny
    m["errors"] = [e for e in (cerr, nerr) if e]
    return m
