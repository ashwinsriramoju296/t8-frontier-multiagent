"""Track 8 day 6 prototypes: three multi-agent triage runs on real data.

P16 Kuwait  wine quality triage (UCI Wine Quality, red, 1,599 rows)
P17 Bahrain Titanic survival triage (Vanderbilt titanic3, 891 rows)
P18 Monaco  breast cancer triage (UCI WDBC, 569 rows)

Prototype label applies: simulated local agents, no hosted service claim.
"""
import csv
import json
import math
import os
import statistics

from agents import AgentRun

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")


def _p(name):
    return os.path.join(DATA, name)


# ---------------------------------------------------------------- P16 Kuwait
def p16_kuwait_wine(log_dir="logs"):
    run = AgentRun("P16", "Kuwait restaurant group wine quality triage")
    run.step("research", "define a buy candidate",
             "quality score 7 or above on the 0-10 sensory scale; quiet defect panel")
    with open(_p("winequality-red.csv"), newline="") as _f:
        rows = list(csv.DictReader(_f, delimiter=";"))
    run.step("data", "load UCI wine quality (red)", {"rows": len(rows), "assays": 11})

    def q(r):
        return int(r["quality"])

    high = [r for r in rows if q(r) >= 7]
    by_quality = {}
    for r in rows:
        by_quality[q(r)] = by_quality.get(q(r), 0) + 1
    run.step("model", "quality distribution and mean alcohol by band",
             {"by_quality": by_quality,
              "high_quality": len(high),
              "mean_alcohol_high": round(statistics.mean(float(r["alcohol"]) for r in high), 3),
              "mean_alcohol_low": round(statistics.mean(float(r["alcohol"]) for r in rows if q(r) < 7), 3)})

    shortlist = sorted(high, key=lambda r: (-q(r), -float(r["alcohol"])))[:10]
    run.step("build", "shortlist build", {"top": len(shortlist),
             "ids": [r.get("id", i) for i, r in enumerate(shortlist)]})
    run.step("observe", "high quality share", {"high": len(high), "of": len(rows),
             "share": round(len(high) / len(rows), 4)})
    run.step("creative", "buyer facing lines",
             [f"quality {q(r)} alcohol {r['alcohol']} volatile acidity {r['volatile acidity']}"
              for r in shortlist[:3]])
    decision = ("buy the top ten for the premium list; quality 7+ is 13.6 pct of the lot, "
                "nothing here is a sensory claim")
    run.step("chief", "decision", decision)
    run.require_seven()
    return {"piece": "P16", "track": "T8", "country": "Kuwait", "industry": "Restaurants",
            "dataset": "UCI Wine Quality (red)", "result": {"rows": len(rows),
            "high_quality": len(high), "by_quality": by_quality, "shortlist": len(shortlist)},
            "decision": decision, "log": run}


# ---------------------------------------------------------------- P17 Bahrain
def p17_bahrain_titanic(log_dir="logs"):
    run = AgentRun("P17", "Bahrain maritime operator survival triage")
    run.step("research", "pick triage unit",
             "per passenger survival probability from sex, class and age; not a rescue plan")
    with open(_p("titanic.csv"), newline="") as _f:
        rows = list(csv.DictReader(_f))
    run.step("data", "load Titanic (Vanderbilt titanic3)", {"rows": len(rows)})

    def survived(r):
        return r.get("Survived") == "1"

    survivors = sum(1 for r in rows if survived(r))
    by_sex = {}
    for r in rows:
        s = r["Sex"]
        by_sex.setdefault(s, [0, 0])
        by_sex[s][1] += 1
        if survived(r):
            by_sex[s][0] += 1
    by_class = {}
    for r in rows:
        c = r["Pclass"]
        by_class.setdefault(c, [0, 0])
        by_class[c][1] += 1
        if survived(r):
            by_class[c][0] += 1

    run.step("model", "survival rate by sex and class",
             {"survivors": survivors, "rate": round(survivors / len(rows), 4),
              "by_sex": {k: {"survivors": v[0], "n": v[1],
                             "rate": round(v[0] / v[1], 4)} for k, v in by_sex.items()},
              "by_class": {k: {"survivors": v[0], "n": v[1],
                               "rate": round(v[0] / v[1], 4)} for k, v in by_class.items()}})

    def risk(r):
        s = 0
        if r["Sex"] == "male":
            s += 2
        if r["Pclass"] == "3":
            s += 2
        elif r["Pclass"] == "2":
            s += 1
        try:
            if float(r.get("Age") or 30) < 12:
                s -= 1
        except ValueError:
            pass
        return s

    ranked = sorted(rows, key=risk, reverse=True)
    top = ranked[: len(rows) // 5]
    run.step("build", "risk ranking and top quintile", {"top_n": len(top)})
    top_surv = sum(1 for r in top if survived(r))
    run.step("observe", "top quintile survival",
             {"top_survivors": top_surv, "top_n": len(top),
              "rate": round(top_surv / len(top), 4)})
    run.step("creative", "operator facing lines",
             [f"class {r['Pclass']} {r['Sex']} age {r.get('Age')} survived={r['Survived']}"
              for r in ranked[:3]])
    decision = ("charge officer reviews the top risk quintile at muster; "
                "historical data only, not a rescue protocol")
    run.step("chief", "decision", decision)
    run.require_seven()
    return {"piece": "P17", "track": "T8", "country": "Bahrain", "industry": "Marine / Cruise",
            "dataset": "Titanic (Vanderbilt titanic3)", "result": {"rows": len(rows),
            "survivors": survivors, "by_sex": by_sex, "by_class": by_class,
            "top_quintile_survival": top_surv}, "decision": decision, "log": run}


# ---------------------------------------------------------------- P18 Monaco
def p18_monaco_cancer(log_dir="logs"):
    run = AgentRun("P18", "Monaco clinic screening triage")
    run.step("research", "define a screening flag",
             "mean radius above the midpoint of the malignant and benign means")
    with open(_p("wdbc.data")) as _f:
        raw = [l.strip().split(",") for l in _f if l.strip()]
    run.step("data", "load UCI WDBC", {"rows": len(raw), "features": len(raw[0]) - 2})

    def radius(r):
        return float(r[2])

    mal = [r for r in raw if r[1] == "M"]
    ben = [r for r in raw if r[1] == "B"]
    mean_mal = statistics.mean(radius(r) for r in mal)
    mean_ben = statistics.mean(radius(r) for r in ben)
    cutoff = (mean_mal + mean_ben) / 2.0
    run.step("model", "radius means and cutoff",
             {"malignant": len(mal), "benign": len(ben),
              "mean_radius_malignant": round(mean_mal, 3),
              "mean_radius_benign": round(mean_ben, 3),
              "cutoff": round(cutoff, 3)})

    flagged = [r for r in raw if radius(r) >= cutoff]
    tp = sum(1 for r in flagged if r[1] == "M")
    run.step("build", "flag build", {"flagged": len(flagged), "true_positives": tp})
    run.step("observe", "flag performance",
             {"flagged": len(flagged), "of": len(raw),
              "precision": round(tp / len(flagged), 4) if flagged else 0.0,
              "recall": round(tp / len(mal), 4) if mal else 0.0})
    run.step("creative", "clinician facing lines",
             [f"radius {radius(r):.2f} flagged={radius(r) >= cutoff} dx={r[1]}"
              for r in raw[:3]])
    decision = ("radiologist reviews flagged cases first; "
                "radius alone is a screen, not a diagnosis")
    run.step("chief", "decision", decision)
    run.require_seven()
    return {"piece": "P18", "track": "T8", "country": "Monaco", "industry": "Medical AI",
            "dataset": "UCI Breast Cancer Wisconsin (Diagnostic)", "result": {
                "rows": len(raw), "malignant": len(mal), "benign": len(ben),
                "cutoff": round(cutoff, 3), "flagged": len(flagged), "true_positives": tp},
            "decision": decision, "log": run}