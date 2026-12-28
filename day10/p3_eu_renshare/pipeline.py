#!/usr/bin/env python3
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import ren, p3_steps as S
PROTO, RUN_DATE = "P3 RENSHARE-EU", "2026-12-28"
PRICE = "EUR 2,400/month per policy analyst seat"
LOG = os.path.join(HERE, "agent_log_p3.json")
DATA = os.path.join(ROOT, "data", "d10", "eu_renewables.json")
PROV = os.path.join(ROOT, "data", "d10", "provenance.json")


def provenance():
    return json.load(open(PROV))["datasets"]["eu_renewables"]


def load_series():
    return ren.load(DATA)


def run():
    prov, series = provenance(), load_series()
    ev = ren.evaluate(series)
    b = ev["balances"]
    st = S.build(prov, ev, PRICE)
    chief = {"logs_read": [x["role"] for x in st]}
    st.append({"role": "Chief", "input": chief,
        "action": "Read the six logs and pick the offer decision",
        "output": {
            "decision": "GO: offer RENSHARE-EU at %s; %s" % (PRICE, ev["status"]),
            "risk_killed": ("Killed the electricity-only headline (%.3f%%): overall is %.3f%%, transport %.3f%%"
                            % (b["REN_ELC"]["latest"], ev["latest"], b["REN_TRA"]["latest"])),
            "next_action": ("Run beside the annual stocktake; compare 2030 fit %.2f%% and %+.2f%%/yr pace"
                            % (ev["linear_2030"], ev["required_cagr_pct"])),
            "buyer": "EU energy policy analyst / trade association", "price": PRICE}, "status": "ok"})
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": prov,
               "trend": {"latest_year": ev["latest_year"], "latest": ev["latest"],
                         "gap_pp": ev["gap_pp"], "required_cagr_pct": ev["required_cagr_pct"],
                         "actual_cagr_pct": ev["actual_cagr_pct"],
                         "linear_2030": ev["linear_2030"], "status": ev["status"]},
               "balances": b, "backtest_2024": ev["backtest_2024"],
               "alert": st[3]["output"], "text": st[5]["output"]}
    log = {"piece": "P3", "track": 8, "day": 10, "prototype": PROTO, "date": RUN_DATE,
           "url": prov["url"], "rows": prov["rows"], "steps": st}
    open(LOG, "w").write(json.dumps(log, separators=(",", ":")))
    return {"prototype": PROTO, "steps": st, "payload": payload}


if __name__ == "__main__":
    print(json.dumps(run()["payload"], indent=1))
