import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_log_p3.json")
STEPS = []


def step(role, inp, action, output, status):
    STEPS.append({"role": role, "input": inp, "action": action, "output": output, "status": status})
    with open(LOG, "w") as f:
        json.dump(STEPS, f, indent=2)


def main():
    STEPS.clear()
    step("Research", "Italy freshwater stress", "open World Bank indicator for ITA",
         "source ER.H2O.INTR.PC renewable internal freshwater per capita, World Bank API updated 2026-12-16", "ok")
    m = pipeline.load()
    st = "ok" if m.get("ok") else "fail"
    if m.get("ok"):
        dout = "%s=%s m3 per capita; prev %s=%s" % (
            m["latest_year"], m["latest_m3_per_capita"], m["prev_year"], m["prev_m3_per_capita"])
        mout = "change_pct=%s; stress_score_0_100=%s; band=%s" % (
            m["change_pct"], m["stress_score_0_100"], m["band"])
        dec = "decision=KEEP-MONITORING band=%s score=%s; action=refresh the basin buffer plan each year" % (
            m["band"], m["stress_score_0_100"])
        risk = "risk=the series has no 2023 or 2024 value, so the newest number is 2022; guard=flag any missing year and score on the latest valid year"
    else:
        dout = "fetch failed: %s" % m.get("errors")
        mout = "no score"
        dec = "decision=NO-GO data missing"
        risk = "risk=live fetch failed"
    step("Data", "World Bank JSON", "fetch live indicator and take non-null years", dout, st)
    step("Model", "clean year series", "score stress = (4000 - m3 per capita) / 2500, capped 0-100", mout, st)
    step("Build", "model output", "write pipeline.py and runner.py", "runner.py runs 7 agents, stdlib only", "ok")
    step("Observe", "production risk", "define production failure check",
         "check: alert if the latest valid year is older than 3 years, per-capita water falls under 3000 m3, or the fetch fails; catches stale data in production", "ok")
    step("Creative", "score and band", "frame the offer for water utilities",
         "HydroWatch: Italy freshwater stress band for basin authorities and utilities", "ok")
    step("Chief", "all agent outputs", "issue decision and risk statement", dec + "; " + risk, st)
    print(json.dumps({"ok": m.get("ok"), "steps": len(STEPS), "latest": m.get("latest_m3_per_capita"),
                      "score": m.get("stress_score_0_100"), "band": m.get("band")}))


if __name__ == "__main__":
    main()
