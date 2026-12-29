"""Cell-level capacity fade gate on the real Severson et al. EV battery cycle data.
Stdlib only. Every threshold is stated here and repeated in the logs."""
import csv
import statistics

CAL_END = 100          # calibration window: cycles 2..100
EOL_AH = 0.88          # 80% of the 1.1 Ah nominal cell capacity
NOMINAL_AH = 1.1
MARGIN_PCT = 0.05      # alarm margin: 5% of the cell early reference capacity
MIN_CYCLES = 100       # a cell needs at least 100 cycles after formation
Q_REF_LO, Q_REF_HI = 0.9, 1.2   # data-quality band for early reference capacity
Q_MAX = 1.2            # data-quality cap: drops noisy channels with spikes


def load(path):
    cells = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            c = int(r["cycle"])
            if c < 2:          # skip cycle 0 (formation) and cycle 1 (first full cycle)
                continue
            cells.setdefault(r["cell_id"], []).append((c, float(r["q_discharge"])))
    for cid in cells:
        cells[cid].sort()
    return cells


def eligible(cells):
    """Cells that pass the stated data-quality filter."""
    out = {}
    for cid, rows in sorted(cells.items()):
        if len(rows) < MIN_CYCLES:
            continue
        q_ref = statistics.median(q for c, q in rows if c <= 10)
        q_max = max(q for c, q in rows)
        if q_ref < Q_REF_LO or q_ref > Q_REF_HI or q_max > Q_MAX:
            continue
        out[cid] = {"rows": rows, "q_ref": q_ref}
    return out


def fit(rows):
    cal = [(c, q) for c, q in rows if c <= CAL_END]
    n = len(cal)
    mc = sum(c for c, _ in cal) / n
    mq = sum(q for _, q in cal) / n
    den = sum((c - mc) ** 2 for c, _ in cal)
    slope = sum((c - mc) * (q - mq) for c, q in cal) / den if den else 0.0
    intercept = mq - slope * mc
    res = [q - (intercept + slope * c) for c, q in cal]
    sd = statistics.pstdev(res) if len(res) > 1 else 0.0
    return {"intercept": intercept, "slope": slope, "resid_sd": sd}


def evaluate_cell(rows, q_ref):
    f = fit(rows)
    margin = MARGIN_PCT * q_ref
    alarm = None
    for c, q in rows:
        if c <= CAL_END:
            continue
        if q < (f["intercept"] + f["slope"] * c) - margin:
            alarm = c
            break
    eol = next((c for c, q in rows if q <= EOL_AH), None)
    health = rows[-1][1] / NOMINAL_AH
    return {"fit": f, "margin": margin, "alarm_cycle": alarm, "eol_cycle": eol,
            "health_latest": health, "last_cycle": rows[-1][0],
            "q_latest": rows[-1][1]}


def evaluate(cells):
    el = eligible(cells)
    per_cell = []
    alerts = hits = missed = false_alarms = below_80 = 0
    leads = []
    slopes = []
    for cid, item in el.items():
        ev = evaluate_cell(item["rows"], item["q_ref"])
        slopes.append(ev["fit"]["slope"] * 100.0)
        if ev["health_latest"] < 0.80:
            below_80 += 1
        alarm, eol = ev["alarm_cycle"], ev["eol_cycle"]
        outcome = "none"
        lead = None
        if alarm is not None:
            alerts += 1
            if eol is not None and alarm <= eol:
                hits += 1
                outcome = "hit"
                lead = eol - alarm
                leads.append(lead)
            elif eol is not None:
                missed += 1
                outcome = "miss"
            else:
                false_alarms += 1
                outcome = "false_alarm"
        elif eol is not None:
            missed += 1
            outcome = "miss"
        per_cell.append({
            "cell_id": cid, "health_latest": round(ev["health_latest"], 4),
            "alarm_cycle": alarm, "eol_cycle": eol, "lead_cycles": lead,
            "outcome": outcome, "fade_ah_per_100_cycles": round(ev["fit"]["slope"] * 100.0, 4),
            "margin_ah": round(ev["margin"], 4), "last_cycle": ev["last_cycle"],
        })
    return {
        "cells_monitored": len(el), "alerts": alerts, "hits": hits,
        "missed_eol": missed, "false_alarms": false_alarms,
        "below_80_latest": below_80,
        "median_fade_ah_per_100": round(statistics.median(slopes), 4),
        "eol_ah": EOL_AH, "soh_threshold": 0.80, "nominal_ah": NOMINAL_AH,
        "margin_pct": MARGIN_PCT, "cal_end": CAL_END,
        "lead_cycles_median": round(statistics.median(leads), 1) if leads else None,
        "lead_cycles_min": min(leads) if leads else None,
        "lead_cycles_max": max(leads) if leads else None,
        "per_cell": per_cell,
    }


def drift(cells):
    """Drift check: first half of monitored cells against the second half."""
    el = eligible(cells)
    ids = sorted(el)
    half = len(ids) // 2
    parts = {"first_half": ids[:half], "second_half": ids[half:]}
    out = {}
    for name, group in parts.items():
        slopes = [fit(el[c]["rows"])["slope"] * 100.0 for c in group]
        healths = [el[c]["rows"][-1][1] / NOMINAL_AH for c in group]
        out[name] = {"cells": len(group),
                     "median_fade_ah_per_100": round(statistics.median(slopes), 4),
                     "mean_health_latest": round(sum(healths) / len(healths), 4)}
    a, b = out["first_half"], out["second_half"]
    out["slope_gap_pct"] = round(
        abs(a["median_fade_ah_per_100"] - b["median_fade_ah_per_100"])
        / max(abs(a["median_fade_ah_per_100"]), 1e-9) * 100.0, 2)
    out["health_gap"] = round(abs(a["mean_health_latest"] - b["mean_health_latest"]), 4)
    return out


def adversarial(cells, drop_ah=0.08):
    """Adversarial check: inject a -drop_ah step at the last cycle of a clean cell."""
    el = eligible(cells)
    clean = None
    for cid, item in el.items():
        ev = evaluate_cell(item["rows"], item["q_ref"])
        if ev["alarm_cycle"] is None and ev["eol_cycle"] is None:
            clean = (cid, item)
            break
    if clean is None:
        clean = next(iter(el.items()))
    cid, item = clean
    before = evaluate_cell(item["rows"], item["q_ref"])
    rows2 = list(item["rows"])
    last_c, last_q = rows2[-1]
    rows2[-1] = (last_c, last_q - drop_ah)
    after = evaluate_cell(rows2, item["q_ref"])
    return {"cell_id": cid, "injected_drop_ah": drop_ah, "injected_cycle": last_c,
            "alarm_before": before["alarm_cycle"], "alarm_after": after["alarm_cycle"],
            "passed": before["alarm_cycle"] is None and after["alarm_cycle"] is not None}
