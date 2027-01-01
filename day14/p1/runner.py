import json, os
import pipeline as pl

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_log_p1.json")


def step(role, inp, action, out, status="ok"):
    return {"role": role, "input": inp, "action": action, "output": out, "status": status}


def run():
    m = pl.load()
    log = [step("Research", "Kuwait energy storage and grid stress",
                "pick real public datasets not used on days 10-12",
                {"datasets": ["NASA POWER Daily API", "World Bank EG.USE.ELEC.KH.PC"]})]
    log.append(step("Data", {"POWER": pl.POWER, "WB": pl.WB},
                    "fetch live readings with one retry, drop -999 fill values",
                    {k: m[k] for k in ("t2m_mean_c", "rh_mean_pct", "solar_mean_kwh_m2",
                                       "wind_mean_m_s", "valid_days", "fill_days_dropped",
                                       "latest_day", "wb_elec_use_kwh_per_capita",
                                       "wb_year", "errors", "ok")}, "ok" if m["ok"] else "failed"))
    if m["ok"]:
        s, b = m["stress_score_0_100"], m["band"]
        log.append(step("Model", {k: m[k] for k in ("t2m_mean_c", "rh_mean_pct", "solar_mean_kwh_m2", "wind_mean_m_s")},
                        "score grid stress (heat, solar, low wind, humidity)",
                        {"stress_score_0_100": s, "band": b}))
        log.append(step("Build", {"stress_score_0_100": s, "band": b},
                        "build operator triage ticket",
                        {"plant": "Kuwait energy storage (prototype)", "stress_score": s, "band": b,
                         "window": "last valid NASA POWER days to 2026-12-30"}))
        log.append(step("Observe", {"valid_days": m["valid_days"], "fill_days_dropped": m["fill_days_dropped"]},
                        "check data coverage and freshness",
                        {"valid_days": m["valid_days"], "latest_day": m["latest_day"],
                         "fresh": m["latest_day"] >= "20261225"}))
        log.append(step("Creative", {"band": b}, "draft one operator action",
                        "Band %s: %s" % (b, "schedule discharge buffer check" if b != "LOW" else "keep normal monitoring")))
        log.append(step("Chief", {"stress_score_0_100": s, "band": b,
                                 "wb_elec_use_kwh_per_capita": m["wb_elec_use_kwh_per_capita"]},
                        "final triage decision",
                        {"decision": "triage %s" % b, "prototype": True, "tasks": 1}))
    else:
        for r in ("Model", "Build", "Observe", "Creative", "Chief"):
            log.append(step(r, {"errors": m["errors"]}, "stop on failed data fetch",
                            {"skipped": True}, "failed"))
    with open(LOG, "w") as f:
        json.dump(log, f, indent=2)
    print("wrote %s steps=%d stress=%s band=%s" % (os.path.basename(LOG), len(log),
          m.get("stress_score_0_100"), m.get("band")))


if __name__ == "__main__":
    run()
