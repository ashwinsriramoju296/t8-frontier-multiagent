#!/usr/bin/env python3
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import grid, p1_steps as S
PROTO, RUN_DATE = "P1 GRIDWATCH-KW", "2026-12-28"
PRICE = "KWD 1,900/month per utility planning desk"
LOG = os.path.join(HERE, "agent_log_p1.json")
DATA = os.path.join(ROOT, "data", "d10", "kuwait_electricity.json")
PROV = os.path.join(ROOT, "data", "d10", "provenance.json")


def provenance():
    return json.load(open(PROV))["datasets"]["kuwait_electricity"]


def load_rows():
    return grid.load(DATA)


def run():
    prov, rows = provenance(), load_rows()
    ev = grid.evaluate(rows)
    bt = ev["backtest"][0]
    st = S.build(prov, rows, ev, bt, PRICE)
    chief = {"logs_read": [x["role"] for x in st]}
    missing = ("%d missing years: %s" % (len(ev["missing_years"]), ev["missing_years"])
               if ev["missing_years"] else "the full series")
    st.append({"role": "Chief", "input": chief,
        "action": "Read the six logs and pick the offer decision",
        "output": {
            "decision": "GO: offer GRIDWATCH-KW at %s; state %s" % (PRICE, ev["state"]),
            "risk_killed": ("Killed the linear forecast: holdout error linear %.2f%% vs naive %.2f%%; use naive"
                            % (bt["linear_err_pct"], bt["naive_err_pct"])),
            "next_action": ("Compare the %.0f kWh/capita %d base and %.0f forecast with the utility plan on %s"
                            % (ev["latest_value"], ev["last_year"],
                               ev["forecast_next_year"], missing)),
            "buyer": "Kuwait utility / ministry demand planner", "price": PRICE}, "status": "ok"})
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": prov,
               "trend": {"state": ev["state"], "cagr_5y_pct": ev["cagr_5y_pct"],
                         "latest_value": ev["latest_value"], "latest_year": ev["last_year"],
                         "forecast_next_year": ev["forecast_next_year"]},
               "backtest": ev["backtest"], "missing_years": ev["missing_years"],
               "alert": st[3]["output"], "text": st[5]["output"]}
    log = {"piece": "P1", "track": 8, "day": 10, "prototype": PROTO, "date": RUN_DATE,
           "url": prov["url"], "rows": prov["rows"], "steps": st}
    open(LOG, "w").write(json.dumps(log, separators=(",", ":")))
    return {"prototype": PROTO, "steps": st, "payload": payload}


if __name__ == "__main__":
    print(json.dumps(run()["payload"], indent=1))
