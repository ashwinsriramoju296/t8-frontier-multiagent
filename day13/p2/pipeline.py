import json, urllib.request

OM = ("https://api.open-meteo.com/v1/forecast?latitude=26.23&longitude=50.58&current=temperature_2m,"
      "relative_humidity_2m,wind_speed_10m,wind_gusts_10m,visibility,weather_code,precipitation"
      "&hourly=visibility,wind_gusts_10m&forecast_days=1&timezone=UTC")
OS = "https://opensky-network.org/api/states/all?lamin=25.5&lomin=50.0&lamax=26.6&lomax=51.2"


def fetch(url):
    err = None
    for _ in range(2):  # retry once
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "t8-proto/1.0"})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode()), None
        except Exception as e:
            err = str(e)
    return None, err


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def load():
    om, omerr = fetch(OM)
    osb, oserr = fetch(OS)
    cur = om.get("current", {}) if om else {}
    h = om.get("hourly", {}) if om else {}
    vis = [v for v in h.get("visibility", []) if v is not None]
    gusts = [g for g in h.get("wind_gusts_10m", []) if g is not None]
    states = (osb or {}).get("states") or []
    flights = [{"icao24": s[0], "callsign": (s[1] or "").strip(), "country": s[2], "alt_m": s[7]} for s in states]
    m = {"weather_time_utc": cur.get("time"), "visibility_m": cur.get("visibility"),
         "wind_gusts_kmh": cur.get("wind_gusts_10m"), "weather_code": cur.get("weather_code"),
         "aircraft_count": len(flights), "flights": flights,
         "min_hourly_visibility_m": min(vis) if vis else cur.get("visibility") or 99999,
         "max_hourly_gust_kmh": max(gusts) if gusts else cur.get("wind_gusts_10m") or 0,
         "low_visibility_hours": sum(1 for v in vis if v < 5000),
         "errors": [e for e in (omerr, oserr) if e],
         "ok": bool(cur) and osb is not None}
    if m["ok"]:
        m["risk_score_0_100"] = round(
            clamp(0.45 * (1 - clamp((m["min_hourly_visibility_m"] - 2000) / 18000, 0, 1))
                  + 0.35 * clamp(m["max_hourly_gust_kmh"] / 50, 0, 1)
                  + 0.20 * clamp(m["aircraft_count"] / 10, 0, 1), 0, 1) * 100, 1)
        s = m["risk_score_0_100"]
        m["band"] = "LOW" if s < 35 else ("WATCH" if s < 65 else "HIGH")
    return m
