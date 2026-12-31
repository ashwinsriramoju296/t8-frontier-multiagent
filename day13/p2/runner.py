"""PROTOTYPE P2 - Bahrain airspace / flight movement anomaly watch (7 agents)."""
import json, os
import pipeline as pl

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_log_p2.json")


def step(role, inp, action, out, status="ok"):
    return {"role": role, "input": inp, "action": action, "output": out, "status": status}


def run():
    m = pl.load()
    log = [step("Research", "Bahrain airspace and flight movement anomaly watch",
                "pick live public datasets not used on days 10-12",
                {"datasets": ["Open-Meteo Forecast API (Manama)", "OpenSky Network REST API"]})]
    log.append(step("Data", {"OpenMeteo": pl.OM, "OpenSky": pl.OS},
                    "fetch live weather and airspace state vectors (one retry)",
                    {k: m[k] for k in ("weather_time_utc", "visibility_m", "wind_gusts_kmh", "weather_code",
                                       "aircraft_count", "flights", "errors")},
                    "ok" if m["ok"] else "failed"))
    if m["ok"]:
        s, b = m["risk_score_0_100"], m["band"]
        log.append(step("Model", {k: m[k] for k in ("min_hourly_visibility_m", "max_hourly_gust_kmh", "aircraft_count")},
                        "score airspace movement anomaly risk", {"risk_score_0_100": s, "band": b}))
        log.append(step("Build", {"risk_score_0_100": s, "band": b}, "build Bahrain airspace watch alert",
                        {"airspace": "Bahrain FIR bbox 25.5-26.6N 50.0-51.2E", "risk_score": s,
                         "band": b, "tracked_aircraft": m["aircraft_count"]}))
        log.append(step("Observe", {"hourly_visibility": 24, "hourly_gusts": 24},
                        "find low-visibility hours and peak gust hour",
                        {"low_visibility_hours_under_5000m": m["low_visibility_hours"],
                         "peak_gust_kmh": m["max_hourly_gust_kmh"], "aircraft_seen": m["aircraft_count"]}))
        log.append(step("Creative", {"band": b, "aircraft_count": m["aircraft_count"]}, "draft operator note",
                        "Band %s: %s" % (b, "verify low-visibility window and reroute check" if b != "LOW"
                                         else "normal watch, no alert")))
        log.append(step("Chief", {"risk_score_0_100": s, "band": b}, "final watch decision",
                        {"decision": "watch %s" % b, "prototype": True, "tasks": 1}))
    else:
        for role in ("Model", "Build", "Observe", "Creative", "Chief"):
            log.append(step(role, {"errors": m["errors"]}, "stop on failed data fetch", {"skipped": True}, "failed"))
    with open(LOG, "w") as f:
        json.dump(log, f, indent=2)
    print("wrote %s steps=%d risk=%s band=%s" % (os.path.basename(LOG), len(log),
                                                 m.get("risk_score_0_100"), m.get("band")))


if __name__ == "__main__":
    run()
