"""P3 CLINTRIAGE-MC: 7-agent grounded triage on the UCI Cleveland table."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data", "d09")
FILE = os.path.join(DATA, "cleveland.data")
PROV = os.path.join(DATA, "provenance.json")
LOG = os.path.join(HERE, "agent_log_p3.json")
sys.path.insert(0, HERE)
import clf  # noqa: E402

PROTO = "P3 CLINTRIAGE-MC"
RUN_DATE = "2026-12-27"
PRICE = "EUR 2,100/month per clinic desk"


def provenance():
    if not os.path.exists(PROV):
        raise SystemExit("run python3 fetch_d09.py first (missing %s)" % PROV)
    return json.load(open(PROV))["datasets"]["cleveland"]


def run():
    prov = provenance()
    rows, dropped = clf.load(FILE)
    train, test = clf.split(rows)
    _, _, tr_n, te_n = clf.scale(train, test)
    w, b = clf.fit(tr_n)
    scores = clf.predict(w, b, te_n)
    labels = [y for _, y in te_n]
    model = clf.metrics(scores, labels, 0.5)
    baseline = clf.metrics(clf.baseline(test), labels, 1.0)
    referrals = sum(1 for s in scores if s >= 0.5)
    steps = [
        {"role": "Research", "input": "Monaco cardiology desk; open labelled clinical table",
         "action": "Pick UCI Cleveland; state the baseline rule and the split before training",
         "output": {"dataset": prov["name"], "licence": prov["licence"], "url": prov["url"],
                    "rows": prov["rows"], "target": "num >= 1",
                    "baseline_rule": "ST depression oldpeak >= 1.0 mm",
                    "split": "every 3rd row to test"}, "status": "ok"},
        {"role": "Data", "input": "processed.cleveland.data, 14 columns, '?' for missing",
         "action": "Drop rows with '?' in ca or thal and count them; keep 13 features and label",
         "output": {"rows_raw": prov["rows"], "rows_used": len(rows),
                    "dropped_missing": dropped,
                    "positives": sum(1 for _, y in rows if y),
                    "train_rows": len(train), "test_rows": len(test),
                    "test_positives": sum(labels), "pulled_utc": prov["pulled_utc"]},
         "status": "ok"},
        {"role": "Model", "input": "13 features, standardised on the train split only",
         "action": "Fit logistic regression by gradient descent (600 epochs, lr 0.25), cut 0.5",
         "output": {"weights": {f: round(w[i], 3) for i, f in enumerate(clf.FEATURES)},
                    "bias": round(b, 3), "cut": 0.5, "referrals": referrals}, "status": "ok"},
        {"role": "Build", "input": "Test scores and the baseline on the same rows",
         "action": "Build the CLINTRIAGE-MC payload (schema v1, EUR) with both side by side",
         "output": {"schema": "clintriage_mc.v1", "currency": "EUR", "model": model,
                    "baseline": baseline, "same_test_rows": len(test), "price": PRICE},
         "status": "ok"},
        {"role": "Observe", "input": "Both metric sets on the identical test rows",
         "action": "Compare accuracy, sensitivity, specificity, AUROC; list the confound",
         "output": {"model_minus_baseline_auroc": round(model["auroc"] - baseline["auroc"], 4),
                    "model_minus_baseline_sensitivity": round(model["sensitivity"] - baseline["sensitivity"], 4),
                    "confound": "ca and thal are downstream tests, so this is referral triage, not a first-visit screen",
                    "dropped_rows": dropped}, "status": "ok"},
        {"role": "Creative", "input": "Both metric sets on the same rows",
         "action": "Write one clinic-desk line with real numbers",
         "output": ("CLINTRIAGE-MC: on %d held-out patients the model reaches AUROC %.2f and "
                    "sensitivity %.2f; the oldpeak>=1.0 baseline on the same rows reaches AUROC "
                    "%.2f and sensitivity %.2f." % (len(test), model["auroc"],
                    model["sensitivity"], baseline["auroc"], baseline["sensitivity"])),
         "status": "ok"},
    ]
    chief = {"logs_read": [s["role"] for s in steps], "data": steps[1]["output"],
             "model": steps[2]["output"], "quality": steps[4]["output"]}
    steps.append({"role": "Chief", "input": chief,
                  "action": "Read the six logs; decide only if the model beats the stated baseline",
                  "output": {
                      "decision": ("GO: pilot CLINTRIAGE-MC at EUR 2,100/month per clinic desk; "
                                   "the model beats oldpeak by %.2f AUROC on the same %d rows"
                                   % (model["auroc"] - baseline["auroc"], len(test)))
                      if model["auroc"] > baseline["auroc"] else "NO-GO: baseline matches or beats the model",
                      "risk_killed": "Killed the single-marker screen: oldpeak alone misses %d of %d positives, the model misses %d" % (baseline["fn"], len(test), model["fn"]),
                      "next_action": "Run 200 retrospective referrals with one Monaco cardiology desk and compare the queue order to their triage notes",
                      "buyer": "Monaco private cardiology clinic triage desk",
                      "price": PRICE}, "status": "ok"})
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": prov,
               "rows_used": len(rows), "dropped_missing": dropped,
               "train_rows": len(train), "test_rows": len(test),
               "test_positives": sum(labels), "model": model, "baseline": baseline,
               "same_rows_side_by_side": True, "text": steps[5]["output"]}
    log = {"piece": "P3", "track": 8, "day": 9, "prototype": PROTO, "date": RUN_DATE,
           "dataset": prov["name"], "licence": prov["licence"], "url": prov["url"],
           "rows": prov["rows"], "pulled_utc": prov["pulled_utc"], "steps": steps}
    open(LOG, "w").write(json.dumps(log, separators=(",", ":")))
    return {"prototype": PROTO, "steps": steps, "payload": payload}


if __name__ == "__main__":
    print(json.dumps(run()["payload"], indent=1))
