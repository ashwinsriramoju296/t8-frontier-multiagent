#!/usr/bin/env python3
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import weather, p2_steps as S
PROTO, RUN_DATE = "P2 HEATDECK-BH", "2026-12-28"
PRICE = "BHD 650/month per ground-ops station"
LOG = os.path.join(HERE, "agent_log_p2.json")
DATA = os.path.join(ROOT, "data", "d10", "bahrain_weather.json")
PROV = os.path.join(ROOT, "data", "d10", "provenance.json")


def provenance():
    return json.load(open(PROV))["datasets"]["bahrain_weather"]


def load_rows():
    return weather.load(DATA)


def run():
    prov, rows = provenance(), load_rows()
    ev = weather.evaluate(rows)
    st = S.build(prov, rows, ev, PRICE)
    chief = {"logs_read": [x["role"] for x in st]}
    hd = ev["hazard_days"]
    st.append({"role": "Chief", "input": chief,
        "action": "Read the six logs and pick the offer decision",
        "output": {
            "decision": "GO: offer HEATDECK-BH at %s; %d hazard days" % (PRICE, ev["any_hazard_days"]),
            "risk_killed": ("Killed a heat-only alert: %d wind and %d rain days also stop apron work" % (hd["WIND"], hd["RAIN"])),
            "next_action": ("Run 14 days beside the shift board; compare %s peak %d/7 with stop-work logs" % (ev["peak_date"], ev["peak_points"])),
            "buyer": "Bahrain airport / ground-handler shift lead", "price": PRICE}, "status": "ok"})
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": prov,
               "period": {"first_day": rows[0]["date"], "last_day": rows[-1]["date"],
                          "valid_days": ev["valid_days"], "missing_days": ev["missing_days"]},
               "peak": {"date": ev["peak_date"], "points": ev["peak_points"],
                        "fired": ev["peak_fired"], "state": ev["peak_state"]},
               "hazard_days": hd, "any_hazard_days": ev["any_hazard_days"],
               "last": {"date": ev["last_date"], "state": ev["last_state"]},
               "alert": st[3]["output"], "text": st[5]["output"]}
    log = {"piece": "P2", "track": 8, "day": 10, "prototype": PROTO, "date": RUN_DATE,
           "url": prov["url"], "rows": prov["rows"], "steps": st}
    open(LOG, "w").write(json.dumps(log, separators=(",", ":")))
    return {"prototype": PROTO, "steps": st, "payload": payload}


if __name__ == "__main__":
    print(json.dumps(run()["payload"], indent=1))
