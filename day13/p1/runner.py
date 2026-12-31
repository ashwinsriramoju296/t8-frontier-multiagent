"""PROTOTYPE P1 - Kuwait desalination intake / membrane health triage (7 agents)."""
import json, os
import pipeline as pl

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_log_p1.json")


def step(role, inp, action, out, status="ok"):
    return {"role": role, "input": inp, "action": action, "output": out, "status": status}


def run():
    m = pl.load()
    log = [step("Research", "Kuwait desalination intake and membrane health",
                "pick real public datasets not used on days 10-12",
                {"datasets": ["NASA POWER Daily API", "World Bank Open Data ER.H2O.FWTL.K3"]})]
    log.append(step("Data", {"POWER": pl.POWER, "WorldBank": pl.WB},
                    "fetch live readings with one retry, drop -999 fill values",
                    {k: m[k] for k in ("t2m_mean_c", "rh_mean_pct", "rain_total_mm", "solar_mean_kwh_m2",
                                       "valid_days", "fill_days_dropped", "wb_freshwater_withdrawal_bn_m3",
                                       "wb_year", "errors")},
                    "ok" if m["ok"] else "failed"))
    if m["ok"]:
        s, b = m["risk_score_0_100"], m["band"]
        log.append(step("Model", {k: m[k] for k in ("t2m_mean_c", "rh_mean_pct", "rain_total_mm", "solar_mean_kwh_m2")},
                        "score membrane fouling risk (humidity, heat, solar, low rain)",
                        {"risk_score_0_100": s, "band": b}))
        log.append(step("Build", {"risk_score_0_100": s, "band": b}, "build operator triage ticket",
                        {"plant": "Kuwait desalination (prototype)", "risk_score": s, "band": b,
                         "window": "last valid NASA POWER days up to 2026-12-30"}))
        log.append(step("Observe", {"valid_days": m["valid_days"], "fill_days_dropped": m["fill_days_dropped"]},
                        "check data coverage and freshness",
                        {"valid_days": m["valid_days"], "latest_day": m["latest_day"],
                         "fresh": m["latest_day"] >= "20261225"}))
        log.append(step("Creative", {"band": b}, "draft one operator action",
                        "Band %s: %s" % (b, "schedule intake screen check" if b != "LOW" else "keep normal monitoring")))
        log.append(step("Chief", {"risk_score_0_100": s, "band": b,
                                  "wb_freshwater_withdrawal_bn_m3": m["wb_freshwater_withdrawal_bn_m3"]},
                        "final triage decision", {"decision": "triage %s" % b, "prototype": True, "tasks": 1}))
    else:
        for role in ("Model", "Build", "Observe", "Creative", "Chief"):
            log.append(step(role, {"errors": m["errors"]}, "stop on failed data fetch", {"skipped": True}, "failed"))
    with open(LOG, "w") as f:
        json.dump(log, f, indent=2)
    print("wrote %s steps=%d risk=%s band=%s" % (os.path.basename(LOG), len(log),
                                                 m.get("risk_score_0_100"), m.get("band")))


if __name__ == "__main__":
    run()
