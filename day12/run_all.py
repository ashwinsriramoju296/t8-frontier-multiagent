"""Orchestrator for Track 8 Day 12: runs 3 prototypes in order, writes one run report."""
import json, os, datetime, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
import importlib.util
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

p1m = load("p1m", os.path.join(ROOT, "p1_kw_medicalai", "pipeline.py"))
p2m = load("p2m", os.path.join(ROOT, "p2_bh_bioinstr", "pipeline.py"))
p3m = load("p3m", os.path.join(ROOT, "p3_eu_bioinfo", "pipeline.py"))

REPORT = os.path.join(ROOT, "run_report.json")
run = {"started_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
       "prototypes": []}
for m in (p1m, p2m, p3m):
    r = m.run()
    run["prototypes"].append(r)
    print("ran", r["proto"], r["agents"], "agents")
run["finished_utc"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
run["total_agents"] = sum(p["agents"] for p in run["prototypes"])
with open(REPORT, "w") as f:
    json.dump(run, f, indent=2)
print("Wrote", REPORT)
print(json.dumps(run, indent=2))
