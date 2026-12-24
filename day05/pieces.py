"""Track 8 day 5 prototypes: three multi-agent triage runs on real data.

P13 Monaco  NASA NeoWs close approach triage (live feed, 2026-12-24)
P14 EU      MIT-BIH fleet segment triage (records 101 and 102, real annotations)
P15 Kuwait  Tox21 repurposing shortlist (real excerpt of the published file)
"""
import csv
import json
import math
import os

from agents import AgentRun

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def _p(path):
    return os.path.join(DATA, path)


# ---------------------------------------------------------------- P13 Monaco
def p13_monaco(log_dir="logs"):
    run = AgentRun("P13", "Monaco port authority close approach triage")
    run.step("research", "read NeoWs feed contract",
             "feed returns per-day objects with estimated diameter, miss distance, velocity, hazardous flag")
    feed = json.load(open(_p("neows_2026-12-24.json")))
    run.step("data", "load live NeoWs feed",
             {"source": feed["source"], "date": feed["date"], "objects": feed["count"],
              "fetched": feed["fetched"]})

    objs = feed["objects"]

    def hazard(o):
        size = (o["diameter_km_min"] + o["diameter_km_max"]) / 2.0
        closeness = 1.0 / max(o["lunar"], 0.01)
        speed = o["velocity_kph"] / 100000.0
        score = 100.0 * size * closeness + 10.0 * speed + (25.0 if o["hazardous"] else 0.0)
        return round(score, 3)

    scored = sorted((dict(o, score=hazard(o)) for o in objs), key=lambda x: -x["score"])
    run.step("model", "size x closeness + speed + hazardous flag",
             [{"name": o["name"], "lunar": o["lunar"], "score": o["score"]} for o in scored])

    def tier(o):
        if o["lunar"] < 5 or (o["hazardous"] and o["lunar"] < 15):
            return "P1"
        if o["lunar"] < 20 or o["hazardous"]:
            return "P2"
        return "P3"

    for o in scored:
        o["tier"] = tier(o)
    run.step("build", "tier assignment and packet build",
             {"packet_fields": ["name", "approach_full", "lunar", "velocity_kph", "tier"]})
    counts = {t: sum(1 for o in scored if o["tier"] == t) for t in ("P1", "P2", "P3")}
    nearest = min(objs, key=lambda o: o["lunar"])
    run.step("observe", "tier counts and nearest approach",
             {"counts": counts, "nearest": nearest["name"], "nearest_lunar": nearest["lunar"]})

    def note(o):
        return (f"{o['name']} passes at {o['lunar']:.1f} lunar distances on {o['approach_full']}, "
                f"{o['velocity_kph']:.0f} km/h, tier {o['tier']}")

    run.step("creative", "one line per P1 object", [note(o) for o in scored if o["tier"] == "P1"][:3])
    decision = ("port duty officer watches the P1 list only; P2 goes in the weekly brief; "
                "P3 needs no action")
    run.step("chief", "decision", decision)
    run.require_seven()
    return {"piece": "P13", "track": "T8", "country": "Monaco", "industry": "Space/Mission Control",
            "dataset": "NASA NeoWs API", "result": {"counts": counts, "nearest": nearest["name"]},
            "decision": decision, "queue": scored, "log": run}


# ------------------------------------------------------------------- P14 EU
def p14_eu_fleet(log_dir="logs"):
    run = AgentRun("P14", "EU hospital fleet ECG segment triage")
    run.step("research", "pick triage unit",
             "5 minute segments per bed, flag rate and rhythm instability, not beat level")
    raw = json.load(open(_p("mitdb_beats_101_102.json")))
    ann = {}
    for r, a in raw.items():
        t, beats = 0, []
        for d in a["beats_delta"].split(","):
            t += int(d)
            beats.append(t)
        ann[r] = {"beats": beats, "fs": a["fs"], "sig_len": a["sig_len"]}
    run.step("data", "load MIT-BIH beat annotations (delta encoded)",
             {"records": {r: {"beats": len(ann[r]["beats"]), "fs": ann[r]["fs"],
                              "sig_len": ann[r]["sig_len"]} for r in ("101", "102")}})

    def segments(rec, seg_s=300):
        a = ann[rec]
        fs = a["fs"]
        out = []
        nb = int(a["sig_len"] // (fs * seg_s)) + 1
        for s in range(nb):
            lo, hi = s * fs * seg_s, (s + 1) * fs * seg_s
            beats = [b for b in a["beats"] if lo <= b < hi]
            if len(beats) < 2:
                out.append({"rec": rec, "seg": s, "beats": len(beats), "bpm": 0.0, "cv": 0.0})
                continue
            rr = [(y - x) / fs for x, y in zip(beats, beats[1:])]
            med = sorted(rr)[len(rr) // 2]
            mean = sum(rr) / len(rr)
            var = sum((x - mean) ** 2 for x in rr) / (len(rr) - 1) if len(rr) > 1 else 0.0
            out.append({"rec": rec, "seg": s, "beats": len(beats),
                        "bpm": round(60.0 / med, 1) if med else 0.0,
                        "cv": round(math.sqrt(var) / mean, 3) if mean else 0.0})
        return out

    segs = segments("101") + segments("102")
    run.step("model", "per segment rate and RR variability", {"segments": len(segs)})

    def flag(s):
        fl = []
        if s["bpm"] and (s["bpm"] < 50 or s["bpm"] > 100):
            fl.append("rate")
        if s["cv"] > 0.20:
            fl.append("rhythm")
        return fl

    for s in segs:
        s["flags"] = flag(s)
    run.step("build", "flag join and escalation rows",
             {"rows": sum(1 for s in segs if s["flags"])})
    flagged = [s for s in segs if s["flags"]]
    worst = sorted(flagged, key=lambda s: (-len(s["flags"]), -s["cv"]))[:5]
    run.step("observe", "flagged segments and worst five",
             {"flagged": len(flagged), "of": len(segs), "worst": worst})

    def line(s):
        return f"bed {s['rec']} min {s['seg'] * 5}-{s['seg'] * 5 + 5}: {s['bpm']} bpm, cv {s['cv']}, {', '.join(s['flags'])}"

    run.step("creative", "nurse facing lines", [line(s) for s in worst[:3]])
    decision = ("charge nurse reviews the five worst segments at shift handover; "
                "rate only flags stay in the queue")
    run.step("chief", "decision", decision)
    run.require_seven()
    return {"piece": "P14", "track": "T8", "country": "EU", "industry": "Medical AI",
            "dataset": "MIT-BIH Arrhythmia (mitdb 101, 102)",
            "result": {"segments": len(segs), "flagged": len(flagged), "worst": worst[:3]},
            "decision": decision, "log": run}


# ---------------------------------------------------------------- P15 Kuwait
def p15_kuwait_repurpose(log_dir="logs"):
    run = AgentRun("P15", "Kuwait pharma repurposing shortlist")
    run.step("research", "define a repurposing candidate",
             "active in one nuclear receptor assay, quiet in the stress response assays")
    rows = list(csv.DictReader(open(_p("tox21_100.csv"))))
    run.step("data", "load Tox21 excerpt", {"compounds": len(rows), "assays": 12})

    NR = ["NR-AR", "NR-AR-LBD", "NR-AhR", "NR-Aromatase", "NR-ER", "NR-ER-LBD", "NR-PPAR-gamma"]
    SR = ["SR-ARE", "SR-ATAD5", "SR-HSE", "SR-MMP", "SR-p53"]

    def lab(r, a):
        v = (r.get(a) or "").strip()
        return None if v == "" else int(float(v))

    def score(r):
        nr = [a for a in NR if lab(r, a) == 1]
        sr_pos = sum(1 for a in SR if lab(r, a) == 1)
        sr_lab = sum(1 for a in SR if lab(r, a) is not None)
        if len(nr) != 1 or sr_lab == 0:
            return None
        return {"mol_id": r["mol_id"],
                "target_assay": nr[0],
                "sr_positives": sr_pos,
                "sr_labelled": sr_lab,
                "cleanliness": round(1.0 - sr_pos / sr_lab, 3)}

    cands = [c for c in (score(r) for r in rows) if c]
    run.step("model", "single receptor hit and quiet stress panel",
             {"candidates": len(cands), "of": len(rows)})
    cands.sort(key=lambda c: (-c["cleanliness"], c["mol_id"]))
    run.step("build", "shortlist build", {"top": cands[:5]})
    by_assay = {}
    for c in cands:
        by_assay[c["target_assay"]] = by_assay.get(c["target_assay"], 0) + 1
    run.step("observe", "target assay spread", by_assay)

    def line(c):
        return f"{c['mol_id']} hits {c['target_assay']} only, stress panel {c['sr_positives']}/{c['sr_labelled']} positive"

    run.step("creative", "chemist facing lines", [line(c) for c in cands[:3]])
    decision = ("take the top five into a dose response check; "
                "nothing here is a safety claim")
    run.step("chief", "decision", decision)
    run.require_seven()
    return {"piece": "P15", "track": "T8", "country": "Kuwait", "industry": "Bioinformatics/Genomics",
            "dataset": "Tox21 (DeepChem)", "result": {"candidates": len(cands), "by_assay": by_assay,
                                                      "top": cands[:5]},
            "decision": decision, "log": run}
