"""P2 YARDLOGIC-BH: 7-agent maintenance triage on the real AI4I 2020 table."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data", "d09")
CSV = os.path.join(DATA, "ai4i2020.csv")
PROV = os.path.join(DATA, "provenance.json")
LOG = os.path.join(HERE, "agent_log_p2.json")
sys.path.insert(0, HERE)
import triage  # noqa: E402

PROTO = "P2 YARDLOGIC-BH"
RUN_DATE = "2026-12-27"
PRICE = "BHD 780/month per yard"


def provenance():
    if not os.path.exists(PROV):
        raise SystemExit("run python3 fetch_d09.py first (missing %s)" % PROV)
    return json.load(open(PROV))["datasets"]["ai4i"]


def run():
    prov = provenance()
    rows = triage.load(CSV)
    scored = triage.worklist(rows)
    band = triage.bands(scored)
    top = scored[0]
    lift = triage.lift(scored, "P1")
    failures = sum(int(r["Machine failure"]) for r in rows)
    base = round(100.0 * failures / len(rows), 2)
    p1 = [r for r in scored if r["priority"] == "P1"]
    modes = {m: sum(int(r[m]) for r in rows) for m in ("TWF", "HDF", "PWF", "OSF", "RNF")}
    steps = [
        {"role": "Research", "input": "Bahrain yacht refit yard service desk; open sensor table",
         "action": "Select a labelled public table and state the physics rules first",
         "output": {"dataset": prov["name"], "licence": prov["licence"], "url": prov["url"],
                    "rows": prov["rows"],
                    "rules": ["HDF delta<8.6K", "PWF power<3.5kW or >9kW",
                              "OSF wear*torque>type limit", "TWF wear>=200min"]}, "status": "ok"},
        {"role": "Data", "input": "ai4i2020.csv, 14 columns, 10000 rows",
         "action": "Parse with csv; keep UDI and the five failure-mode flags",
         "output": {"rows": len(rows), "failures": failures, "base_failure_rate_pct": base,
                    "modes": modes, "pulled_utc": prov["pulled_utc"]}, "status": "ok"},
        {"role": "Model", "input": "Temperatures, rpm, torque, tool wear, product type",
         "action": "Score 0-100 from the worst physical margin; rank; band P1-P4",
         "output": {"top_uid": top["uid"], "top_score": top["score"], "top_mode": top["mode"],
                    "p1_assets": len(p1), "bands": band, "p1_lift_over_base": lift},
         "status": "ok"},
        {"role": "Build", "input": "Ranked worklist and bands",
         "action": "Build the payload and serve the worklist on a stdlib HTTP handler",
         "output": {"schema": "yardlogic_bh.v1", "currency": "BHD",
                    "routes": ["/health", "/worklist?limit=20&priority=P1", "/asset/<udi>"],
                    "top3": [{k: r[k] for k in ("uid", "product", "score", "priority",
                                                "mode", "action")} for r in scored[:3]],
                    "price": PRICE}, "status": "ok"},
        {"role": "Observe", "input": "Bands joined to real failure flags",
         "action": "Measure failure rate per band and the P1 lift",
         "output": {"bands": band, "p1_lift_over_base": lift, "base_failure_rate_pct": base,
                    "p4_failure_rate_pct": band["P4"]["failure_rate_pct"]}, "status": "ok"},
        {"role": "Creative", "input": "Top asset, counts, lift",
         "action": "Write one service-manager line with real counts",
         "output": ("YARDLOGIC-BH: %d of %d assets in P1 at %s base failure rate; top UDI %d "
                    "(%s) scores %d/100 on %s; P1 carries %.2fx the base failure rate."
                    % (len(p1), len(rows), str(base) + "%", top["uid"], top["product"],
                       top["score"], top["mode"], lift)), "status": "ok"},
    ]
    chief = {"logs_read": [s["role"] for s in steps], "data": steps[1]["output"],
             "model": steps[2]["output"], "quality": steps[4]["output"]}
    steps.append({"role": "Chief", "input": chief,
                  "action": "Read the six logs and set the pilot decision",
                  "output": {
                      "decision": ("GO: pilot YARDLOGIC-BH at BHD 780/month per yard; %d assets in "
                                   "P1 and %.2fx base lift" % (len(p1), lift)) if lift >= 2 else "NO-GO: lift below 2x",
                      "risk_killed": "Killed model training: four stated physics rules put %d assets in P1 at a %s failure rate, so no labels are needed to rank work" % (len(p1), str(band["P1"]["failure_rate_pct"]) + "%"),
                      "next_action": "Load one yard's 90 days of lift-truck and tender-engine rows into the handler and compare the P1 queue to their breakdown log",
                      "buyer": "Bahrain yacht refit yard / dealer service manager",
                      "price": PRICE}, "status": "ok"})
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": prov,
               "rows": len(rows), "failures": failures, "base_failure_rate_pct": base,
               "bands": band, "p1_lift": lift,
               "top": {k: top[k] for k in ("uid", "product", "score", "priority",
                                           "mode", "action")},
               "routes": steps[3]["output"]["routes"], "text": steps[5]["output"]}
    log = {"piece": "P2", "track": 8, "day": 9, "prototype": PROTO, "date": RUN_DATE,
           "dataset": prov["name"], "licence": prov["licence"], "url": prov["url"],
           "rows": prov["rows"], "pulled_utc": prov["pulled_utc"], "steps": steps}
    open(LOG, "w").write(json.dumps(log, separators=(",", ":")))
    return {"prototype": PROTO, "steps": steps, "payload": payload, "rows": rows}


if __name__ == "__main__":
    print(json.dumps(run()["payload"], indent=1))
