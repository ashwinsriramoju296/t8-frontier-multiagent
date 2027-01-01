import json, urllib.request

URL = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tour_occ_ninat"
       "?format=JSON&lang=EN&geo=FR&unit=NR&nace_r2=I551-I553&c_resid=TOTAL&sinceTimePeriod=2020")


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


def parse(d):
    t = d["dimension"]["time"]["category"]["index"]
    v = d["value"]
    return sorted((k, v.get(str(i))) for k, i in t.items() if v.get(str(i)) is not None)


def score(rows):
    if len(rows) < 2:
        return {"ok": False}
    (y0, n0), (y1, n1) = rows[-2], rows[-1]
    yoy = (n1 - n0) / n0 * 100
    s = round(clamp(50 + yoy * 10, 0, 100), 1)
    band = "LOW" if s < 40 else ("WATCH" if s < 70 else "HIGH")
    return {"ok": True, "latest_year": y1, "latest_nights": n1, "prev_year": y0,
            "prev_nights": n0, "yoy_pct": round(yoy, 2),
            "demand_score_0_100": s, "band": band}


def load():
    d, err = fetch(URL)
    if not d:
        return {"ok": False, "errors": [err]}
    m = score(parse(d))
    m["updated"] = d.get("updated")
    m["errors"] = []
    return m
