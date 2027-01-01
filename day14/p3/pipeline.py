import json, urllib.request

AQ = "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=43.7384&longitude=7.4246&current=pm10,pm2_5,ozone,nitrogen_dioxide&timezone=auto"
WB = "https://api.worldbank.org/v2/country/MCO/indicator/IT.NET.USER.ZS?format=json&per_page=10&date=2010:2023"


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


def load():
    a, aerr = fetch(AQ)
    w, werr = fetch(WB)
    cur = (a or {}).get("current", {})
    pm10 = cur.get("pm10")
    pm25 = cur.get("pm2_5")
    ozone = cur.get("ozone")
    no2 = cur.get("nitrogen_dioxide")
    wb_val, wb_year = None, None
    if w and len(w) > 1:
        for row in w[1]:
            if row.get("value") is not None:
                wb_val, wb_year = row["value"], row["date"]
                break
    m = {"pm10": pm10, "pm2_5": pm25, "ozone": ozone, "no2": no2,
         "latest_time": cur.get("time"),
         "wb_internet_users_pct": wb_val, "wb_year": wb_year,
         "errors": [e for e in (aerr, werr) if e],
         "ok": pm25 is not None and ozone is not None}
    if m["ok"]:
        m["digital_risk_0_100"] = round(
            (0.40 * clamp((pm25 or 0) / 60, 0, 1)
             + 0.30 * clamp((ozone or 0) / 120, 0, 1)
             + 0.20 * clamp((pm10 or 0) / 80, 0, 1)
             + 0.10 * clamp((no2 or 0) / 60, 0, 1)) * 100, 1)
        s = m["digital_risk_0_100"]
        m["band"] = "LOW" if s < 35 else ("WATCH" if s < 65 else "HIGH")
    return m
