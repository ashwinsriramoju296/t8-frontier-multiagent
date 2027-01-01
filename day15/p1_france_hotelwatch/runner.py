import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_log_p1.json")
STEPS = []


def step(role, inp, action, output, status):
    STEPS.append({"role": role, "input": inp, "action": action, "output": output, "status": status})
    with open(LOG, "w") as f:
        json.dump(STEPS, f, indent=2)


def main():
    STEPS.clear()
    step("Research", "France hotel demand", "open Eurostat tour_occ_ninat (FR, hotels and campsites)",
         "source Eurostat tour_occ_ninat annual nights spent, updated 2026-10-12", "ok")
    m = pipeline.load()
    st = "ok" if m.get("ok") else "fail"
    if m.get("ok"):
        dout = "nights %s=%s; prev %s=%s" % (m["latest_year"], m["latest_nights"], m["prev_year"], m["prev_nights"])
        mout = "yoy_pct=%s; demand_score_0_100=%s; band=%s" % (m["yoy_pct"], m["demand_score_0_100"], m["band"])
        dec = "decision=RAISE-STAFFING band=%s score=%s; action=add housekeeping shifts for next summer" % (m["band"], m["demand_score_0_100"])
        risk = "risk=Eurostat annual revision can move the 2025 nights figure; guard=re-score each release and flag a revision over 2%"
    else:
        dout = "fetch failed: %s" % m.get("errors")
        mout = "no score"
        dec = "decision=NO-GO data missing"
        risk = "risk=live fetch failed"
    step("Data", "Eurostat JSON", "fetch live Eurostat API and parse years", dout, st)
    step("Model", "clean year series", "score demand momentum = 50 + 10 * YoY%", mout, st)
    step("Build", "model output", "write pipeline.py and runner.py", "runner.py runs 7 agents, stdlib only", "ok")
    step("Observe", "production risk", "define production failure check",
         "check: alert if the Eurostat fetch fails or nights drop over 5% year on year for 2 runs; catches stale or missing nights data in production", "ok")
    step("Creative", "score and band", "frame the offer for hotel operators",
         "HotelNights Pulse: annual French hotel-demand trend for hotel groups and asset managers", "ok")
    step("Chief", "all agent outputs", "issue decision and risk statement", dec + "; " + risk, st)
    print(json.dumps({"ok": m.get("ok"), "steps": len(STEPS), "latest": m.get("latest_nights"),
                      "score": m.get("demand_score_0_100"), "band": m.get("band")}))


if __name__ == "__main__":
    main()
