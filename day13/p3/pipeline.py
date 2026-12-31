import json, urllib.request

OM = ("https://api.open-meteo.com/v1/forecast?latitude=43.7384&longitude=7.4246&current=temperature_2m,"
      "precipitation,wind_gusts_10m,weather_code&hourly=precipitation_probability,wind_gusts_10m"
      "&forecast_days=1&timezone=UTC")
AQ = "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=43.7384&longitude=7.4246&current=pm10,pm2_5"
POWER = ("https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,PRECTOTCORR,WS2M,"
         "ALLSKY_SFC_SW_DWN&community=RE&longitude=7.4246&latitude=43.7384&start=20261218&end=20261230&format=JSON")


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
    om, omerr = fetch(OM)
    aq, aqerr = fetch(AQ)
    pw, pwerr = fetch(POWER)
    cur = om.get("current", {}) if om else {}
    h = om.get("hourly", {}) if om else {}
    aqc = aq.get("current", {}) if aq else {}
    par = pw["properties"]["parameter"] if pw else {}
    clean = lambda k: {d: v for d, v in par.get(k, {}).items() if v != -999.0}
    t2m, pr, ws = clean("T2M"), clean("PRECTOTCORR"), clean("WS2M")
    mean = lambda d: round(sum(d.values()) / len(d), 3) if d else None
    gusts, pp = h.get("wind_gusts_10m", []), h.get("precipitation_probability", [])
    vg = [(g, i) for i, g in enumerate(gusts) if g is not None]
    max_gust, gi = max(vg) if vg else (cur.get("wind_gusts_10m") or 0, 0)
    m = {"temp_c": cur.get("temperature_2m"), "wind_gust_kmh_now": cur.get("wind_gusts_10m"),
         "precip_mm_now": cur.get("precipitation"), "pm10": aqc.get("pm10"), "pm2_5": aqc.get("pm2_5"),
         "power_t2m_mean_c": mean(t2m), "power_rain_total_mm": round(sum(pr.values()), 3) if pr else None,
         "power_ws2m_mean_ms": mean(ws), "power_valid_days": len(t2m),
         "max_gust_kmh": max_gust, "peak_gust_time_utc": h["time"][gi] if h.get("time") else None,
         "max_precip_prob_pct": max([p for p in pp if p is not None], default=0),
         "hours_rain_prob_over_50": sum(1 for p in pp if p is not None and p > 50),
         "hourly_gusts": len(gusts), "errors": [e for e in (omerr, aqerr, pwerr) if e],
         "ok": bool(cur) and bool(aqc) and bool(t2m)}
    if m["ok"]:
        rain_total = sum(pr.values()) if pr else 0.0
        s = round(clamp(0.40 * clamp(m["max_gust_kmh"] / 60, 0, 1)
                        + 0.30 * clamp(m["max_precip_prob_pct"] / 100, 0, 1)
                        + 0.20 * clamp(rain_total / 5, 0, 1)
                        + 0.10 * clamp((m["pm10"] or 0) / 50, 0, 1), 0, 1) * 100, 1)
        m["risk_score_0_100"] = s
        m["band"] = "LOW" if s < 35 else ("WATCH" if s < 65 else "HIGH")
    return m
