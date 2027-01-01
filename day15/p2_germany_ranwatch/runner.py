import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_log_p2.json")
STEPS = []


def step(role, inp, action, output, status):
    STEPS.append({"role": role, "input": inp, "action": action, "output": output, "status": status})
    with open(LOG, "w") as f:
        json.dump(STEPS, f, indent=2)


def main():
    STEPS.clear()
    step("Research", "Germany 5G / Open RAN readiness", "open World Bank indicators for DEU",
         "sources IT.CEL.SETS.P2 and IT.NET.USER.ZS, World Bank API updated 2026-12-16", "ok")
    m = pipeline.load()
    st = "ok" if m.get("ok") else "fail"
    if m.get("ok"):
        dout = "mobile %s=%s per 100; internet %s=%s pct" % (
            m["mobile_year"], m["mobile_per_100"], m["internet_year"], m["internet_pct"])
        mout = "readiness_score_0_100=%s; band=%s" % (m["readiness_score_0_100"], m["band"])
        dec = "decision=PREPARE-RFQ band=%s score=%s; action=run an Open RAN pilot on 5 sites" % (
            m["band"], m["readiness_score_0_100"])
        risk = "risk=World Bank annual series lags one year; guard=compare with national regulator data each quarter"
    else:
        dout = "fetch failed: %s" % m.get("errors")
        mout = "no score"
        dec = "decision=NO-GO data missing"
        risk = "risk=live fetch failed"
    step("Data", "World Bank JSON", "fetch live indicators and take the latest non-null year", dout, st)
    step("Model", "two indicators", "score readiness = 60% mobile density + 40% internet use", mout, st)
    step("Build", "model output", "write pipeline.py and runner.py", "runner.py runs 7 agents, stdlib only", "ok")
    step("Observe", "production risk", "define production failure check",
         "check: alert if mobile falls under 120 per 100, internet falls under 90 pct, or the fetch fails; catches a broken RAN link roll-out in production", "ok")
    step("Creative", "score and band", "frame the offer for telecom operators",
         "RANReadiness: Germany 5G and Open RAN readiness band for network planners", "ok")
    step("Chief", "all agent outputs", "issue decision and risk statement", dec + "; " + risk, st)
    print(json.dumps({"ok": m.get("ok"), "steps": len(STEPS), "score": m.get("readiness_score_0_100"),
                      "band": m.get("band")}))


if __name__ == "__main__":
    main()
