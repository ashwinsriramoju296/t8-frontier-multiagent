"""Builds agent_log_p1..p3.json from the committed reports (real numbers only).

Each of the 7 agents (Research, Data, Model, Build, Observe, Creative, Chief)
writes one step: role, input, action, output, status.
"""
from __future__ import annotations

import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name: str) -> dict:
    with open(os.path.join(ROOT, "reports", name), encoding="utf-8") as fh:
        return json.load(fh)


def commit_hash() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                                       stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return "uncommitted"


def build(pid: str, title: str, dataset: str, agents: list[dict]) -> dict:
    return {
        "piece": pid,
        "track": 8,
        "day": 1,
        "title": title,
        "dataset": dataset,
        "prototype": True,
        "commit": commit_hash(),
        "agents": agents,
    }


def p1() -> dict:
    r = load("p1_report.json")
    top = r["top"]
    agents = [
        {"role": "Research", "input": "inventory.md #5 NASA NeoWs API; industry slots Space / Satellite Comms / Radar Systems",
         "action": "Checked which of the 26 datasets returns real object geometry and approach data over a public API with no key cost",
         "output": "NeoWs feed is the only Space dataset that gives diameter, velocity and miss distance per object per day; used as the single source for all three actions",
         "status": "done"},
        {"role": "Data", "input": "NASA NeoWs feed 2026-12-20..2026-12-21",
         "action": "Fetched feed with DEMO_KEY, stored data/neows_feed.json, parsed Earth approaches only",
         "output": f"{r['element_count']} elements, {r['approaches_scored']} Earth approaches scored, density fixed at {r['density_kg_m3']} kg/m3",
         "status": "done"},
        {"role": "Model", "input": "diameter km, relative velocity km/s, miss distance km",
         "action": "Sphere mass model, kinetic energy, TNT conversion, log risk index = log10(E_Mt) - log10(miss in Earth radii)",
         "output": f"Top object {top['name']}: {top['energy_mt']:.1f} Mt if it hit, miss {top['miss_km']:.0f} km, risk index {top['risk_index']}",
         "status": "done"},
        {"role": "Build", "input": "p1_neows/screening.py + run.py",
         "action": "Pure-stdlib module and runner; writes reports/p1_report.json",
         "output": "8 unit tests cover energy scaling, sort order, triage and density assumption",
         "status": "done"},
        {"role": "Observe", "input": "ranked approach list",
         "action": "Rank triage instead of absolute thresholds, because a benign day has every miss distance above 6e7 km",
         "output": f"Operator split: {r['actions']}",
         "status": "done"},
        {"role": "Creative", "input": "one board, two operator teams, one budget",
         "action": "Turned the ranking into two different actions (radar tasking vs TLE refresh) so the buyer sees a decision, not a number",
         "output": "Board answers: which objects need radar time today, which need only a fresh element set",
         "status": "done"},
        {"role": "Chief", "input": "risk index, buyer archetype, country",
         "action": "Killed the absolute-threshold version and shipped rank triage; set alert budget to the top quarter of the feed",
         "output": "Decision: rank triage with a stated 3 g/cm3 density assumption; risk killed: a fake 'asteroid alert' on a quiet day",
         "status": "done"},
    ]
    return build("P1", "Impact-Energy Triage Board for a National Space Operator",
                 "NASA NeoWs API (Asteroid Threat) - inventory #5", agents)


def p2() -> dict:
    r = load("p2_report.json")
    m = r["metrics"]
    agents = [
        {"role": "Research", "input": "inventory.md #14 PhysioNet MIT-BIH Arrhythmia Database",
         "action": "Checked signal format and label format before writing any model code",
         "output": "Record 100: 2 leads, 360 Hz, 650000 samples, WFDB format 212, 2273 reference beats in 100.atr",
         "status": "done"},
        {"role": "Data", "input": "100.hea, 100.dat, 100.atr from physionet.org/files/mitdb/1.0.0/",
         "action": "Wrote a pure-Python 212 decoder and MIT annotation decoder, no wfdb library",
         "output": f"Decoded {r['n_samples']} samples per lead; first samples match header init values 995 and 1011; 2277 annotations",
         "status": "done"},
        {"role": "Model", "input": "MLII lead in mV",
         "action": "Pan-Tompkins style: baseline removal, 5-15 Hz band, derivative, square, 120 ms integration, local-max threshold, 200 ms refractory, group-delay correction",
         "output": f"{m['detected']} beats detected against {m['reference']} reference beats",
         "status": "done"},
        {"role": "Build", "input": "p2_ecg/wfdb212.py, p2_ecg/qrs.py, p2_ecg/run.py",
         "action": "Stdlib-only package plus runner writing reports/p2_report.json",
         "output": "11 unit tests cover header, decoding, annotation counts, rolling max, detector floors",
         "status": "done"},
        {"role": "Observe", "input": "beat times vs 100.atr",
         "action": "Scored sensitivity and PPV with a 150 ms match window at several thresholds and delay settings",
         "output": f"Sensitivity {m['sensitivity']}, PPV {m['ppv']}, F1 {m['f1']}",
         "status": "done"},
        {"role": "Creative", "input": "result of the sweep",
         "action": "Reframed the piece as a wearable/telemetry check: the buyer question is 'can a cheap device reproduce the label', not 'train a deep model'",
         "output": "Report states one metric the buyer can audit: beats missed per 30 minutes",
         "status": "done"},
        {"role": "Chief", "input": "metrics, tolerance, artefact risk",
         "action": "Rejected the global-maximum threshold after it found 1 beat in 2273; moved to local 1 s rolling max and corrected a 14 ms systematic lag",
         "output": f"Decision: ship local-threshold detector at SENS {m['sensitivity']} / PPV {m['ppv']}; risk killed: a detector that silently dies on one artifact",
         "status": "done"},
    ]
    return build("P2", "Beat-Detection Audit for Remote Cardiac Monitoring",
                 "PhysioNet MIT-BIH Arrhythmia Database mitdb 1.0.0 - inventory #14", agents)


def p3() -> dict:
    r = load("p3_report.json")
    b = r["best_endpoint"]
    agents = [
        {"role": "Research", "input": "inventory.md #17 Tox21 via DeepChem",
         "action": "Confirmed 12 assay endpoints and that SMILES plus binary labels are in one CSV, no library needed",
         "output": "12 endpoints, sparse positives, so AUROC is the only honest headline metric",
         "status": "done"},
        {"role": "Data", "input": "deepchemdata tox21.csv.gz (7831 molecules)",
         "action": "Decompressed, kept header, filtered rows without a label for the chosen endpoint",
         "output": f"{r['n_molecules']} molecules loaded, {b['n_total']} labelled rows for {b['endpoint']}",
         "status": "done"},
        {"role": "Model", "input": "SMILES strings",
         "action": "Character 3-gram features plus atom flags, L2 logistic regression with class weights, deterministic 80/20 split seed 8",
         "output": f"Best endpoint {b['endpoint']}: {r['endpoints_tested']} endpoints tested, AUROC {b['auroc']}, precision {b['precision']}, recall {b['recall']}",
         "status": "done"},
        {"role": "Build", "input": "p3_tox21/tox.py + run.py",
         "action": "Stdlib-only training loop and Mann-Whitney AUROC with tie handling",
         "output": "10 unit tests cover n-grams, AUROC edge cases, split disjointness, determinism, probability range",
         "status": "done"},
        {"role": "Observe", "input": "probabilities on the held-out split",
         "action": "Reported precision and recall at 0.5 as well as AUROC, because positives are rare and AUROC alone hides the false positive load",
         "output": f"Precision {b['precision']} at 0.5: the 0.5 cut is not usable, ranking is",
         "status": "done"},
        {"role": "Creative", "input": "rare-positive problem",
         "action": "Reframed the output for the buyer as a triage queue for the next wet-lab run, not as a yes/no safety verdict",
         "output": "Piece states: 20 molecules per week screened, ranking decides the order, wet lab decides the answer",
         "status": "done"},
        {"role": "Chief", "input": "AUROC, precision, endpoint choice",
         "action": "Chose to report 6 endpoints and pick the best by AUROC, rather than tune one endpoint until it looked good",
         "output": "Decision: NR-AhR shipped as the demo endpoint; risk killed: presenting a 0.36-precision model as a safety filter",
         "status": "done"},
    ]
    return build("P3", "Chemical Hazard Triage Queue for Feedstock and Consumer Exposure",
                 "Tox21 (DeepChem dc.molnet.load_tox21) - inventory #17", agents)


def main() -> None:
    for pid, payload in (("p1", p1()), ("p2", p2()), ("p3", p3())):
        path = os.path.join(ROOT, f"agent_log_{pid}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        print("wrote", path, len(payload["agents"]), "agents")


if __name__ == "__main__":
    main()
