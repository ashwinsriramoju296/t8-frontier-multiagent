import json, urllib.request

OM = "https://api.open-meteo.com/v1/forecast?latitude=26.2285&longitude=50.5860&current=temperature_2m,relative_humidity_2m,wind_speed_10m&timezone=auto"
KP = "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json"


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
    o, oerr = fetch(OM)
    k, kerr = fetch(KP)
    cur = (o or {}).get("current", {})
    temp = cur.get("temperature_2m")
    rh = cur.get("relative_humidity_2m")
    wind = cur.get("wind_speed_10m")
    kp_val = None
    if isinstance(k, list) and len(k) > 1:
        last = k[-1]
        try:
            kp_val = float(last.get("Kp"))
        except Exception:
            kp_val = None
    m = {"temp_c": temp, "rh_pct": rh, "wind_kmh": wind,
         "kp_index": kp_val, "latest_time": cur.get("time"),
         "errors": [e for e in (oerr, kerr) if e],
         "ok": temp is not None and rh is not None and kp_val is not None}
    if m["ok"]:
        m["link_risk_0_100"] = round(
            (0.40 * clamp((kp_val or 0) / 9, 0, 1)
             + 0.25 * clamp((rh or 0) / 100, 0, 1)
             + 0.20 * clamp((wind or 0) / 40, 0, 1)
             + 0.15 * clamp((temp or 0) / 45, 0, 1)) * 100, 1)
        s = m["link_risk_0_100"]
        m["band"] = "LOW" if s < 35 else ("WATCH" if s < 65 else "HIGH")
    return m
