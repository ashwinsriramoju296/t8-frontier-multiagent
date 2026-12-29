"""Hourly sepsis early-warning gate on the real PhysioNet Challenge 2019
training set A stays. Stdlib only. One stated score, one stated alarm cut."""
import csv
import glob
import os
import statistics

ALARM_SCORE = 3          # SIRS+MAP score 3 or more triggers the ward alarm
CONSECUTIVE = 2          # the score must hold for 2 consecutive hours
SIRS_TEMP_HI, SIRS_TEMP_LO = 38.0, 36.0
SIRS_HR = 90.0
SIRS_RESP = 20.0
SIRS_WBC_HI, SIRS_WBC_LO = 12.0, 4.0
MAP_LOW = 65.0
LEAD_TARGET_H = 6        # a useful alarm arrives at least 6 h before labelled onset


def _num(raw):
    if raw is None or raw == "" or raw == "NaN":
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def sirs_map_score(v):
    s = 0
    if v.get("HR") is not None and v["HR"] > SIRS_HR:
        s += 1
    if v.get("Temp") is not None and (v["Temp"] > SIRS_TEMP_HI or v["Temp"] < SIRS_TEMP_LO):
        s += 1
    if v.get("Resp") is not None and v["Resp"] > SIRS_RESP:
        s += 1
    if v.get("WBC") is not None and (v["WBC"] > SIRS_WBC_HI or v["WBC"] < SIRS_WBC_LO):
        s += 1
    if v.get("MAP") is not None and v["MAP"] < MAP_LOW:
        s += 1
    return s


def load_stays(folder):
    stays = []
    for path in sorted(glob.glob(os.path.join(folder, "*.psv"))):
        last = {}
        rows = []
        with open(path, newline="") as fh:
            for r in csv.DictReader(fh, delimiter="|"):
                v = {}
                for k in ("HR", "Temp", "Resp", "WBC", "MAP", "SBP", "Lactate", "O2Sat"):
                    x = _num(r.get(k))
                    if x is not None:
                        last[k] = x
                    v[k] = last.get(k)
                rows.append({"ICULOS": int(float(r["ICULOS"])),
                             "label": int(float(r["SepsisLabel"])),
                             "score": sirs_map_score(v),
                             "HR": v["HR"], "Temp": v["Temp"], "MAP": v["MAP"],
                             "Lactate": v["Lactate"]})
        stays.append({"stay": os.path.basename(path), "rows": rows})
    return stays


def auroc(scores, labels):
    pairs = sorted(zip(scores, labels))
    pos = sum(labels)
    neg = len(labels) - pos
    if not pos or not neg:
        return None
    rank_sum = 0.0
    i = 0
    while i < len(pairs):
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        avg_rank = (i + 1 + j) / 2.0
        rank_sum += avg_rank * sum(1 for k in range(i, j) if pairs[k][1] == 1)
        i = j
    return (rank_sum - pos * (pos + 1) / 2.0) / (pos * neg)


def alarm_condition(rows, i):
    if i < CONSECUTIVE - 1:
        return False
    return all(rows[j]["score"] >= ALARM_SCORE for j in range(i - CONSECUTIVE + 1, i + 1))


def evaluate(stays):
    detected = missed = false_alarm_stays = 0
    late = 0
    septic_stays = non_septic_stays = 0
    leads = []
    false_hours = non_sepsis_hours = 0
    all_scores = []
    all_labels = []
    per_stay = []
    for s in stays:
        rows = s["rows"]
        onset = next((i for i, r in enumerate(rows) if r["label"] == 1), None)
        alarm = next((i for i in range(len(rows)) if alarm_condition(rows, i)), None)
        for i, r in enumerate(rows):
            all_scores.append(r["score"])
            all_labels.append(r["label"])
            if r["label"] == 0:
                non_sepsis_hours += 1
                if alarm_condition(rows, i):
                    false_hours += 1
        row = {"stay": s["stay"], "hours": len(rows), "onset_hour": None,
               "alarm_hour": rows[alarm]["ICULOS"] if alarm is not None else None,
               "lead_hours": None, "outcome": "non_sepsis"}
        if onset is not None:
            septic_stays += 1
            onset_h = rows[onset]["ICULOS"]
            row["onset_hour"] = onset_h
            if alarm is not None and rows[alarm]["ICULOS"] < onset_h:
                detected += 1
                lead = onset_h - rows[alarm]["ICULOS"]
                leads.append(lead)
                row["lead_hours"] = lead
                row["outcome"] = "early"
            elif alarm is not None:
                late += 1
                missed += 1
                row["outcome"] = "late"
            else:
                missed += 1
                row["outcome"] = "no_alarm"
        else:
            non_septic_stays += 1
            if alarm is not None:
                false_alarm_stays += 1
                row["outcome"] = "false_alarm"
        per_stay.append(row)
    return {
        "stays": len(stays), "hours": len(all_scores), "septic_stays": septic_stays,
        "non_septic_stays": non_septic_stays, "detected_early": detected,
        "missed": missed, "missed_late": late, "false_alarm_stays": false_alarm_stays,
        "false_alarm_hours": false_hours, "non_sepsis_hours": non_sepsis_hours,
        "false_alarm_rate": round(false_hours / non_sepsis_hours, 4) if non_sepsis_hours else None,
        "lead_mean_hours": round(sum(leads) / len(leads), 1) if leads else None,
        "lead_median_hours": round(statistics.median(leads), 1) if leads else None,
        "lead_min_hours": min(leads) if leads else None,
        "lead_max_hours": max(leads) if leads else None,
        "early_6h": sum(1 for x in leads if x >= LEAD_TARGET_H),
        "alarm_score": ALARM_SCORE, "alarm_consecutive": CONSECUTIVE,
        "lead_target_h": LEAD_TARGET_H,
        "auroc": round(auroc(all_scores, all_labels), 4),
        "per_stay": per_stay,
    }


def drift(stays):
    half = len(stays) // 2
    parts = {"first_half": stays[:half], "second_half": stays[half:]}
    out = {}
    for name, group in parts.items():
        ev = evaluate(group)
        hrs = [r["HR"] for s in group for r in s["rows"] if r["HR"] is not None]
        out[name] = {
            "stays": len(group), "septic_stays": ev["septic_stays"],
            "detected_early": ev["detected_early"],
            "false_alarm_stays": ev["false_alarm_stays"],
            "mean_hr": round(sum(hrs) / len(hrs), 2) if hrs else None,
            "false_alarm_rate": ev["false_alarm_rate"],
        }
    a, b = out["first_half"], out["second_half"]
    out["hr_gap"] = round(abs(a["mean_hr"] - b["mean_hr"]), 2)
    out["septic_gap"] = abs(a["septic_stays"] - b["septic_stays"])
    return out


def adversarial():
    """A synthetic all-normal stay must stay silent; adding 3 criteria must alarm."""
    normal = {"HR": 75.0, "Temp": 37.0, "Resp": 16.0, "WBC": 7.0, "MAP": 80.0}
    normal_score = sirs_map_score(normal)
    bad = {"HR": 105.0, "Temp": 38.6, "Resp": 24.0, "WBC": 7.0, "MAP": 80.0}
    bad_score = sirs_map_score(bad)
    one = dict(normal, HR=105.0)
    return {"normal_score": normal_score, "one_abnormal_score": sirs_map_score(one),
            "three_abnormal_score": bad_score,
            "passed": normal_score == 0 and normal_score < ALARM_SCORE <= bad_score}
