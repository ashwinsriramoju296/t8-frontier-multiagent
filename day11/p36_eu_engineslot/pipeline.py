#!/usr/bin/env python3
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import cmapss, p36_steps as S
PROTO, RUN_DATE = "P36 ENGINESLOT-EU", "2026-12-29"
PRICE = "EUR 6,200 per fleet"
LOG = os.path.join(HERE, "agent_log_p36.json")
DATA = os.path.join(ROOT, "data", "d11", "cmapss")
PROV = os.path.join(ROOT, "data", "d11", "provenance.json")


def provenance():
    return json.load(open(PROV))["datasets"]["cmapss"]


def load_rows():
    train_rows = cmapss.load_rows(os.path.join(DATA, "train_FD001.txt"))
    test_rows = cmapss.load_rows(os.path.join(DATA, "test_FD001.txt"))
    true_rul = cmapss.load_rul(os.path.join(DATA, "RUL_FD001.txt"))
    return train_rows, test_rows, true_rul


def run():
    prov = provenance()
    train_rows, test_rows, true_rul = load_rows()
    train_groups = cmapss.group(train_rows)
    test_groups = cmapss.group(test_rows)
    ev = cmapss.evaluate(train_groups, test_groups, true_rul, train_rows)
    dr = cmapss.drift(train_groups, test_groups)
    model = cmapss.fit(train_groups, train_rows)
    adv = cmapss.adversarial(model, test_groups, true_rul)
    st = S.build(prov, ev, dr, adv, PRICE)
    chief = {"logs_read": [x["role"] for x in st]}
    st.append({"role": "Chief", "input": chief,
        "action": "Read the six logs and pick the offer decision",
        "output": {
            "decision": ("GO: offer ENGINESLOT-EU at %s; flag a unit when predicted RUL <= %.0f "
                         "cycles and book a slot in the +/- %d cycle window"
                         % (PRICE, ev["window_cycles"], ev["slot_half"])),
            "risk_killed": ("Killed a fixed-interval fleet maintenance calendar: the gate flags %d of %d "
                            "units with %d hits, %d false flags and %d missed at %.0f cycles, RMSE %.2f "
                            "cycles (NASA score %.1f); freezing sensor %d lifts RMSE by %.2f cycles"
                            % (ev["flagged_units"], ev["test_units"], ev["hits"], ev["false_flags"],
                               ev["missed"], ev["window_cycles"], ev["rmse"], ev["nasa_score"],
                               adv["sensor_frozen"], adv["rmse_change"])),
            "next_action": ("Test the gate on FD002-FD004 (multiple operating conditions) before a fleet "
                            "pilot; review the %d false flags that sit outside the 45-cycle window"
                            % ev["false_flags"]),
            "buyer": "EU airline fleet maintenance planning lead", "price": PRICE},
        "status": "ok"})
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": prov,
               "gate": {k: v for k, v in ev.items() if k not in ("units", "predictions", "true_rul")},
               "units": ev["units"], "drift": dr, "adversarial": adv,
               "text": st[5]["output"]}
    log = {"piece": "P36", "track": 8, "day": 11, "prototype": PROTO, "date": RUN_DATE,
           "url": prov["url"], "rows": prov["train_rows"], "steps": st}
    open(LOG, "w").write(json.dumps(log, separators=(",", ":")))
    return {"prototype": PROTO, "steps": st, "payload": payload}


if __name__ == "__main__":
    print(json.dumps(run()["payload"], indent=1))
