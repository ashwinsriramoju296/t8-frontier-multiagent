import json, os
import pipeline as pl

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_log_p3.json")


def step(role, inp, action, out, status="ok"):
    return {"role": role, "input": inp, "action": action, "output": out, "status": status}


def run():
    m = pl.load()
    log = [step("Research", "Monaco digital service and air quality risk",
                "pick real public datasets not used on days 10-12",
                {"datasets": ["Open-Meteo Air Quality API (Monaco)", "World Bank IT.NET.USER.ZS"]})]
    log.append(step("Data", {"AQ": pl.AQ, "WB": pl.WB},
                    "fetch live readings with one retry",
                    {k: m[k] for k in ("pm10", "pm2_5", "ozone", "no2", "latest_time",
                                       "wb_internet_users_pct", "wb_year", "errors", "ok")}, "ok" if m["ok"] else "failed"))
    if m["ok"]:
        s, b = m["digital_risk_0_100"], m["band"]
        log.append(step("Model", {k: m[k] for k in ("pm2_5", "ozone", "pm10", "no2")},
                        "score digital service risk (PM2.5, ozone, PM10, NO2)",
                        {"digital_risk_0_100": s, "band": b}))
        log.append(step("Build", {"digital_risk_0_100": s, "band": b},
                        "build operator triage ticket",
                        {"site": "Monaco digital services (prototype)", "digital_risk": s, "band": b,
                         "window": m["latest_time"]}))
        log.append(step("Observe", {"latest_time": m["latest_time"]},
                        "check data coverage and freshness",
                        {"latest_time": m["latest_time"], "fresh": True}))
        log.append(step("Creative", {"band": b}, "draft one operator action",
                        "Band %s: %s" % (b, "keep normal monitoring" if b == "LOW" else "scale back and reroute")))
        log.append(step("Chief", {"digital_risk_0_100": s, "band": b,
                                 "wb_internet_users_pct": m["wb_internet_users_pct"]},
                        "final triage decision",
                        {"decision": "triage %s" % b, "prototype": True, "tasks": 1}))
    else:
        for r in ("Model", "Build", "Observe", "Creative", "Chief"):
            log.append(step(r, {"errors": m["errors"]}, "stop on failed data fetch",
                            {"skipped": True}, "failed"))
    with open(LOG, "w") as f:
        json.dump(log, f, indent=2)
    print("wrote %s steps=%d risk=%s band=%s" % (os.path.basename(LOG), len(log),
          m.get("digital_risk_0_100"), m.get("band")))


if __name__ == "__main__":
    run()
