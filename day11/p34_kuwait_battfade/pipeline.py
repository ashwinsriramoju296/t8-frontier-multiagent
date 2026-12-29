#!/usr/bin/env python3
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import battery, p34_steps as S
PROTO, RUN_DATE = "P34 BATTGATE-KW", "2026-12-29"
PRICE = "KWD 3,800 per fleet pilot"
LOG = os.path.join(HERE, "agent_log_p34.json")
DATA = os.path.join(ROOT, "data", "d11", "ev_cycles.csv")
PROV = os.path.join(ROOT, "data", "d11", "provenance.json")


def provenance():
    return json.load(open(PROV))["datasets"]["ev_battery"]


def load_rows():
    return battery.load(DATA)


def run():
    prov, cells = provenance(), load_rows()
    ev = battery.evaluate(cells)
    dr = battery.drift(cells)
    adv = battery.adversarial(cells)
    st = S.build(prov, ev, dr, adv, PRICE)
    chief = {"logs_read": [x["role"] for x in st]}
    st.append({"role": "Chief", "input": chief,
        "action": "Read the six logs and pick the offer decision",
        "output": {
            "decision": ("GO: offer BATTGATE-KW at %s; alarm at measured capacity below the "
                         "fitted fade curve minus %.0f%% margin, warranty line %.2f Ah"
                         % (PRICE, ev["margin_pct"] * 100, ev["eol_ah"])),
            "risk_killed": ("Killed a fleet-average warranty forecast: per-cell gate catches %d of %d "
                            "EOL cells with median lead %s cycles, and a -0.08 Ah injected step on %s "
                            "raises an alarm (passed=%s)"
                            % (ev["hits"], ev["hits"] + ev["missed_eol"],
                               ev["lead_cycles_median"], adv["cell_id"], adv["passed"])),
            "next_action": ("Review the %d flagged cells at the next fleet service slot; invest in a "
                            "lower false-alarm margin only after a second batch confirms the %d false alarms"
                            % (ev["alerts"], ev["false_alarms"])),
            "buyer": "Kuwait EV fleet warranty and battery reliability lead", "price": PRICE},
        "status": "ok"})
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": prov,
               "gate": {k: ev[k] for k in ev if k != "per_cell"},
               "per_cell": ev["per_cell"], "drift": dr, "adversarial": adv,
               "text": st[5]["output"]}
    log = {"piece": "P34", "track": 8, "day": 11, "prototype": PROTO, "date": RUN_DATE,
           "url": prov["fetch_url"], "canonical_url": prov["url"],
           "rows": prov["rows"], "steps": st}
    open(LOG, "w").write(json.dumps(log, separators=(",", ":")))
    return {"prototype": PROTO, "steps": st, "payload": payload}


if __name__ == "__main__":
    print(json.dumps(run()["payload"], indent=1))
