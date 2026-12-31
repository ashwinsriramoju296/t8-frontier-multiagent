# PROTOTYPE P3 - Monaco race event weather and track risk watch (7 agents).
import json, os
import pipeline as pl

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_log_p3.json")
KEYS_DATA = ("temp_c", "wind_gust_kmh_now", "precip_mm_now", "pm10", "pm2_5",
             "power_t2m_mean_c", "power_rain_total_mm", "power_valid_days", "errors")


def step(role, inp, action, out, status="ok"):
    return {"role": role, "input": inp, "action": action, "output": out, "status": status}


def run():
    m = pl.load()
    s, b = m.get("risk_score_0_100"), m.get("band")
    log = [step("Research", "Monaco race event crowd, weather and track risk watch",
                "pick real public datasets not used on days 10-12",
                {"datasets": ["Open-Meteo Forecast API (Monaco)", "Open-Meteo Air Quality API (Monaco)",
                              "NASA POWER Daily API (Monaco)"]})]
    log.append(step("Data", {"forecast": pl.OM, "air": pl.AQ, "power": pl.POWER},
                    "fetch live forecast, air quality, NASA POWER (retry once)",
                    {k: m[k] for k in KEYS_DATA}, "ok" if m["ok"] else "failed"))
    if m["ok"]:
        log.append(step("Model", {k: m[k] for k in ("max_gust_kmh", "max_precip_prob_pct",
                                                    "power_rain_total_mm", "pm10")},
                        "score race-day weather and track risk", {"risk_score_0_100": s, "band": b}))
        log.append(step("Build", {"risk_score_0_100": s, "band": b}, "build Monaco race event risk card",
                        {"venue": "Monaco circuit (prototype)", "risk_score": s, "band": b,
                         "peak_gust_time_utc": m["peak_gust_time_utc"], "peak_gust_kmh": m["max_gust_kmh"]}))
        log.append(step("Observe", {"hourly_gusts": m["hourly_gusts"], "power_valid_days": m["power_valid_days"]},
                        "find peak gust window, check coverage",
                        {"peak_gust_time_utc": m["peak_gust_time_utc"], "peak_gust_kmh": m["max_gust_kmh"],
                         "hours_rain_prob_over_50": m["hours_rain_prob_over_50"]}))
        log.append(step("Creative", {"band": b, "peak_gust_kmh": m["max_gust_kmh"]}, "draft race control note",
                        "Band %s: %s" % (b, "flag %s UTC gust window for grandstand and trackside checks"
                                         % m["peak_gust_time_utc"] if b != "LOW" else "normal event watch")))
        log.append(step("Chief", {"risk_score_0_100": s, "band": b}, "final event risk decision",
                        {"decision": "race watch %s" % b, "prototype": True, "tasks": 1}))
    else:
        for role in ("Model", "Build", "Observe", "Creative", "Chief"):
            log.append(step(role, {"errors": m["errors"]}, "stop on failed data fetch", {"skipped": True}, "failed"))
    with open(LOG, "w") as f:
        json.dump(log, f, indent=2)
    print("wrote %s steps=%d risk=%s band=%s" % (os.path.basename(LOG), len(log), s, b))


if __name__ == "__main__":
    run()
