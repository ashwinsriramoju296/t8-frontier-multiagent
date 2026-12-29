#!/usr/bin/env python3
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import sepsis, p35_steps as S
PROTO, RUN_DATE = "P35 SEPSISGATE-BH", "2026-12-29"
PRICE = "BHD 2,600 per ward"
LOG = os.path.join(HERE, "agent_log_p35.json")
DATA = os.path.join(ROOT, "data", "d11", "sepsis_setA")
PROV = os.path.join(ROOT, "data", "d11", "provenance.json")


def provenance():
    return json.load(open(PROV))["datasets"]["sepsis"]


def load_rows():
    return sepsis.load_stays(DATA)


def run():
    prov, stays = provenance(), load_rows()
    ev = sepsis.evaluate(stays)
    dr = sepsis.drift(stays)
    adv = sepsis.adversarial()
    st = S.build(prov, ev, dr, adv, PRICE)
    chief = {"logs_read": [x["role"] for x in st]}
    st.append({"role": "Chief", "input": chief,
        "action": "Read the six logs and pick the offer decision",
        "output": {
            "decision": ("GO: offer SEPSISGATE-BH at %s; ward alarm at SIRS+MAP score >= %d "
                         "with a %d h lead target" % (PRICE, ev["alarm_score"], ev["lead_target_h"])),
            "risk_killed": ("Killed a silent-ward sepsis screen: the gate alarms %d of %d septic "
                            "stays early (mean lead %.1f h), and an all-normal stay scores %d and "
                            "never alarms (passed=%s)"
                            % (ev["detected_early"], ev["septic_stays"], ev["lead_mean_hours"],
                               adv["normal_score"], adv["passed"])),
            "next_action": ("Run the gate on the full training_setA and the hidden test set A before "
                            "any ward pilot; cut the %d missed stays with qSOFA/lactate review"
                            % ev["missed"]),
            "buyer": "Bahrain hospital ward sepsis quality lead", "price": PRICE},
        "status": "ok"})
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": prov,
               "gate": {k: ev[k] for k in ev if k != "per_stay"},
               "per_stay": ev["per_stay"], "drift": dr, "adversarial": adv,
               "text": st[5]["output"]}
    log = {"piece": "P35", "track": 8, "day": 11, "prototype": PROTO, "date": RUN_DATE,
           "url": prov["url"], "rows": prov["rows"], "steps": st}
    open(LOG, "w").write(json.dumps(log, separators=(",", ":")))
    return {"prototype": PROTO, "steps": st, "payload": payload}


if __name__ == "__main__":
    print(json.dumps(run()["payload"], indent=1))
