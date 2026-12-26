"""P1 AIRGUARD-KW: 7-agent pipeline on live Open-Meteo air quality, Kuwait."""
import json
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE.parent / "agent_log_p1.json"
SAMPLE = HERE / "sample_kuwait_air_quality.json"
URL = ("https://air-quality-api.open-meteo.com/v1/air-quality?latitude=29.3759&longitude=47.9774"
       "&hourly=pm10,pm2_5,ozone,nitrogen_dioxide&past_days=2&forecast_days=3&timezone=Asia%2FKuwait")
PROTO = "P1 AIRGUARD-KW"
RUN_DATE = "2026-12-26"


def load_data(live=False):
    if live:
        import urllib.request
        req = urllib.request.Request(URL, headers={"User-Agent": "Track8-Day8/1.0"})
        h = json.loads(urllib.request.urlopen(req, timeout=30).read())["hourly"]
        return {"start": h["time"][0], "hours": len(h["time"]), "pm10": h["pm10"],
                "pm2_5": h["pm2_5"], "ozone": h["ozone"], "nitrogen_dioxide": h["nitrogen_dioxide"]}
    return json.loads(SAMPLE.read_text())


def times(d):
    t0 = datetime.fromisoformat(d["start"])
    return [(t0 + timedelta(hours=i)).isoformat(timespec="minutes") for i in range(d["hours"])]


def score(d):
    pm10, pm25 = d["pm10"], d["pm2_5"]
    ts = times(d)
    hz = [max(a / 45.0, b / 15.0) for a, b in zip(pm10, pm25)]
    rs = [min(100, round(100 * x / 8)) for x in hz]
    pe = [hz[0]] + [(hz[i - 1] + hz[i]) / 2 for i in range(1, len(hz))]
    i = hz.index(max(hz))
    fc = [(ts[k], hz[k], rs[k]) for k in range(len(ts)) if ts[k] >= RUN_DATE + "T00:00"]
    fp = max(fc, key=lambda r: r[1])
    return {"hours": len(ts), "pm10_mean": round(sum(pm10) / len(pm10), 2), "pm10_max": max(pm10),
            "pm25_mean": round(sum(pm25) / len(pm25), 2), "pm25_max": max(pm25),
            "hazard_max": round(max(hz), 2), "peak_time": ts[i], "peak_risk": rs[i],
            "severe_hours": sum(1 for x in pe if x >= 4), "watch_hours": sum(1 for x in hz if x >= 1),
            "forecast_max_hazard": round(fp[1], 2), "forecast_peak_time": fp[0],
            "forecast_peak_risk": fp[2]}


def quality(d):
    ts = times(d)
    dt = [datetime.fromisoformat(t) for t in ts]
    gaps = sum(1 for a, b in zip(dt, dt[1:]) if b - a != timedelta(hours=1))
    bad = sum(1 for v in d["pm10"] + d["pm2_5"] if v is None or v < 0)
    return {"gaps": gaps, "bad_values": bad,
            "coverage_pct": round(100 * (d["hours"] - gaps) / d["hours"], 1),
            "start": ts[0], "end": ts[-1],
            "lag_days": (datetime(2026, 12, 26) - datetime.fromisoformat(ts[0])).days}


def run(live=False):
    d = load_data(live)
    s = score(d)
    q = quality(d)
    steps = [
        {"role": "Research", "input": "Kuwait refinery HSE brief; public hourly air quality",
         "action": "Set WHO 2021 24h thresholds (PM2.5 15, PM10 45 ug/m3); pick Open-Meteo Air Quality API",
         "output": {"thresholds": {"pm2_5": 15, "pm10": 45}, "source": "Open-Meteo Air Quality API", "url": URL},
         "status": "ok"},
        {"role": "Data", "input": "Kuwait City 29.3759N 47.9774E; 120 hourly samples",
         "action": "Load hourly PM10, PM2.5, ozone, NO2 and summarise",
         "output": {"hours": s["hours"], "pm10_mean": s["pm10_mean"], "pm10_max": s["pm10_max"],
                    "pm25_mean": s["pm25_mean"], "pm25_max": s["pm25_max"]},
         "status": "ok"},
        {"role": "Model", "input": "Hourly PM10 and PM2.5",
         "action": "Hazard ratio max(PM10/45, PM2.5/15); risk 0-100 = 100*ratio/8 capped; severe needs 2h mean ratio >= 4",
         "output": {"hazard_max": s["hazard_max"], "peak_time": s["peak_time"], "peak_risk": s["peak_risk"],
                    "severe_hours": s["severe_hours"], "watch_hours": s["watch_hours"],
                    "forecast_max_hazard": s["forecast_max_hazard"], "forecast_peak_time": s["forecast_peak_time"],
                    "forecast_peak_risk": s["forecast_peak_risk"]},
         "status": "ok"},
        {"role": "Build", "input": "Model risk summary",
         "action": "Build AIRGUARD-KW alert payload (schema v1, currency KWD)",
         "output": {"schema": "airguard_kw_alert.v1", "site": "Kuwait City industrial belt",
                    "severity": "SEVERE" if s["severe_hours"] else "WATCH",
                    "peak_time": s["peak_time"], "risk": s["peak_risk"],
                    "forecast_peak": s["forecast_peak_time"], "forecast_risk": s["forecast_peak_risk"]},
         "status": "ok"},
        {"role": "Observe", "input": "Raw hourly series",
         "action": "Check hourly gaps, negative or null values, coverage and lag",
         "output": q, "status": "ok" if q["gaps"] == 0 and q["bad_values"] == 0 else "warn"},
        {"role": "Creative", "input": "Risk summary and forecast peak",
         "action": "Write one operator alert line with real numbers",
         "output": ("AIRGUARD-KW: Kuwait City peak PM10 " + str(s["pm10_max"]) + " ug/m3 at " + s["peak_time"]
                    + "; " + str(s["severe_hours"]) + " severe hours; forecast peak " + s["forecast_peak_time"]
                    + " (risk " + str(s["forecast_peak_risk"]) + "/100)."),
         "status": "ok"},
        {"role": "Chief", "input": "All agent outputs",
         "action": "Decide pilot go/no-go, kill one risk, set next action",
         "output": {"decision": "GO: sell AIRGUARD-KW pilot to Kuwait industrial HSE teams at KWD 1,250/month per site",
                    "risk_killed": "Killed a private sensor-network build and single-hour alerting: public hourly API gives 120h coverage at zero hardware, and 2-hour persistence removes single-spike false alarms",
                    "next_action": "Run a 14-day alert pilot with one Kuwait refinery HSE team and compare alerts to their fixed monitors",
                    "buyer": "Kuwait refinery / petrochemical HSE operations manager",
                    "price": "KWD 1,250/month per industrial site"},
         "status": "ok"},
    ]
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": "Open-Meteo Air Quality API", "url": URL,
               "summary": {k: s[k] for k in ("hours", "pm10_mean", "pm10_max", "pm25_mean", "pm25_max",
                                             "hazard_max", "peak_time", "severe_hours", "forecast_max_hazard",
                                             "forecast_peak_time", "forecast_peak_risk")},
               "alert": steps[3]["output"], "text": steps[5]["output"]}
    log = {"prototype": PROTO, "date": RUN_DATE, "steps": steps}
    LOG.write_text(json.dumps(log, indent=1))
    return {"prototype": PROTO, "steps": steps, "log": steps, "payload": payload, "summary": s, "quality": q}


if __name__ == "__main__":
    import sys
    res = run(live="--live" in sys.argv)
    print(json.dumps(res["payload"], indent=1))
