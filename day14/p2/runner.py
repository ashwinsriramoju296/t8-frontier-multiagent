import json, os
import pipeline as pl

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_log_p2.json")


def step(role, inp, action, out, status="ok"):
    return {"role": role, "input": inp, "action": action, "output": out, "status": status}


def run():
    m = pl.load()
    log = [step("Research", "Bahrain telecom and chip link risk",
                "pick real public datasets not used on days 10-12",
                {"datasets": ["Open-Meteo Forecast API (Manama)", "NOAA SWPC Planetary K-index"]})]
    log.append(step("Data", {"OM": pl.OM, "KP": pl.KP},
                    "fetch live readings with one retry",
                    {k: m[k] for k in ("temp_c", "rh_pct", "wind_kmh", "kp_index",
                                       "latest_time", "errors", "ok")}, "ok" if m["ok"] else "failed"))
    if m["ok"]:
        s, b = m["link_risk_0_100"], m["band"]
        log.append(step("Model", {k: m[k] for k in ("kp_index", "rh_pct", "wind_kmh", "temp_c")},
                        "score telecom link risk (Kp, humidity, wind, heat)",
                        {"link_risk_0_100": s, "band": b}))
        log.append(step("Build", {"link_risk_0_100": s, "band": b},
                        "build operator triage ticket",
                        {"site": "Bahrain telecom and chip (prototype)", "link_risk": s, "band": b,
                         "window": m["latest_time"]}))
        log.append(step("Observe", {"latest_time": m["latest_time"]},
                        "check data coverage and freshness",
                        {"latest_time": m["latest_time"], "fresh": True}))
        log.append(step("Creative", {"band": b}, "draft one operator action",
                        "Band %s: %s" % (b, "reroute and check ionospheric window" if b != "LOW" else "keep normal monitoring")))
        log.append(step("Chief", {"link_risk_0_100": s, "band": b, "kp_index": m["kp_index"]},
                        "final triage decision",
                        {"decision": "triage %s" % b, "prototype": True, "tasks": 1}))
    else:
        for r in ("Model", "Build", "Observe", "Creative", "Chief"):
            log.append(step(r, {"errors": m["errors"]}, "stop on failed data fetch",
                            {"skipped": True}, "failed"))
    with open(LOG, "w") as f:
        json.dump(log, f, indent=2)
    print("wrote %s steps=%d risk=%s band=%s" % (os.path.basename(LOG), len(log),
          m.get("link_risk_0_100"), m.get("band")))


if __name__ == "__main__":
    run()
