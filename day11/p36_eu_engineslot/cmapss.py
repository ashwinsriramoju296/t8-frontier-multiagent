"""Engine health and maintenance-slot gate on the real NASA C-MAPSS FD001 data.
Stdlib only. Ridge regression on raw sensors plus early and recent deltas."""
import math
from collections import defaultdict

RUL_CAP = 125.0     # standard C-MAPSS cap on training RUL labels
RIDGE = 1.0         # stated L2 strength
WINDOW = 45.0       # maintenance window: flag a unit when predicted RUL <= 45 cycles
SLOT_HALF = 10      # maintenance slot window is predicted removal cycle +/- 10
NASA_A, NASA_B = 13.0, 10.0   # official asymmetric score constants


def load_rows(path):
    rows = []
    for line in open(path):
        p = line.split()
        if len(p) >= 26:
            rows.append([float(x) for x in p])
    return rows


def load_rul(path):
    return [float(l) for l in open(path) if l.strip()]


def group(rows):
    d = defaultdict(list)
    for r in rows:
        d[int(r[0])].append(r)
    for v in d.values():
        v.sort(key=lambda x: x[1])
    return dict(sorted(d.items()))


def sensor_cols(train_rows):
    cols = list(range(5, 26))
    return [i for i in cols if max(r[i] for r in train_rows) - min(r[i] for r in train_rows) > 1e-9]


def featurize(v, idx, cols):
    r = v[idx]
    raw = [r[i] for i in cols]
    first = v[:min(5, len(v))]
    first_mean = [sum(x[i] for x in first) / len(first) for i in cols]
    last = v[max(0, idx - 4):idx + 1]
    last_mean = [sum(x[i] for x in last) / len(last) for i in cols]
    return raw + [raw[j] - first_mean[j] for j in range(len(cols))] \
               + [raw[j] - last_mean[j] for j in range(len(cols))]


def solve(a, b):
    n = len(b)
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[piv] = a[piv], a[i]
        b[i], b[piv] = b[piv], b[i]
        for r in range(i + 1, n):
            f = a[r][i] / a[i][i]
            for c in range(i, n):
                a[r][c] -= f * a[i][c]
            b[r] -= f * b[i]
    w = [0.0] * n
    for i in range(n - 1, -1, -1):
        w[i] = (b[i] - sum(a[i][j] * w[j] for j in range(i + 1, n))) / a[i][i]
    return w


def fit(train_groups, train_rows):
    cols = sensor_cols(train_rows)
    x_rows = []
    y_rows = []
    for uid, v in train_groups.items():
        last_cycle = v[-1][1]
        for idx, _ in enumerate(v):
            x_rows.append(featurize(v, idx, cols))
            y_rows.append(min(RUL_CAP, last_cycle - v[idx][1]))
    n = len(x_rows)
    d = len(x_rows[0])
    mu = [sum(x[j] for x in x_rows) / n for j in range(d)]
    sd = [math.sqrt(sum((x[j] - mu[j]) ** 2 for x in x_rows) / n) or 1.0 for j in range(d)]
    a = [[0.0] * (d + 1) for _ in range(d + 1)]
    b = [0.0] * (d + 1)
    for x, y in zip(x_rows, y_rows):
        z = [(x[j] - mu[j]) / sd[j] for j in range(d)] + [1.0]
        for i in range(d + 1):
            zi = z[i]
            b[i] += zi * y
            for j in range(i, d + 1):
                a[i][j] += zi * z[j]
    for i in range(d + 1):
        for j in range(i):
            a[i][j] = a[j][i]
    for i in range(d):
        a[i][i] += RIDGE
    w = solve(a, b)
    return {"cols": cols, "mu": mu, "sd": sd, "w": w, "d": d,
            "train_rows": n, "train_units": len(train_groups), "train_last": train_groups}


def predict(model, v):
    f = featurize(v, len(v) - 1, model["cols"])
    d = model["d"]
    z = [(f[j] - model["mu"][j]) / model["sd"][j] for j in range(d)]
    return max(0.0, sum(model["w"][j] * z[j] for j in range(d)) + model["w"][d])


def nasa_score(errs):
    return sum(math.exp(e / NASA_A) - 1 if e < 0 else math.exp(e / NASA_B) - 1 for e in errs)


def evaluate(train_groups, test_groups, true_rul, train_rows):
    model = fit(train_groups, train_rows)
    units = sorted(test_groups)
    preds = [predict(model, test_groups[u]) for u in units]
    errs = [p - a for p, a in zip(preds, true_rul)]
    rmse = math.sqrt(sum(e * e for e in errs) / len(errs))
    mae = sum(abs(e) for e in errs) / len(errs)
    flagged = []
    hits = false_flags = missed = 0
    for u, p, a in zip(units, preds, true_rul):
        in_window = a <= WINDOW
        is_flagged = p <= WINDOW
        if is_flagged:
            last_cycle = int(test_groups[u][-1][1])
            removal = last_cycle + p
            flagged.append({
                "unit": u, "last_cycle": last_cycle,
                "predicted_rul": round(p, 1), "true_rul": int(a),
                "slot_window": [int(round(removal - SLOT_HALF)), int(round(removal + SLOT_HALF))],
                "hit": bool(in_window),
            })
            if in_window:
                hits += 1
            else:
                false_flags += 1
        elif in_window:
            missed += 1
    return {
        "test_units": len(units), "rmse": round(rmse, 2), "mae": round(mae, 2),
        "nasa_score": round(nasa_score(errs), 2),
        "window_cycles": WINDOW, "slot_half": SLOT_HALF,
        "flagged_units": len(flagged), "hits": hits,
        "false_flags": false_flags, "missed": missed,
        "true_in_window": hits + missed, "units": flagged,
        "max_error_abs": round(max(abs(e) for e in errs), 2),
        "model": {"features": model["d"], "train_rows": model["train_rows"],
                  "train_units": model["train_units"], "rul_cap": RUL_CAP,
                  "ridge": RIDGE, "sensors_used": len(model["cols"])},
        "predictions": [round(p, 2) for p in preds], "true_rul": [int(a) for a in true_rul],
    }


def drift(train_groups, test_groups):
    """Drift check: first 30 vs last 30 cycles of every test engine, per sensor."""
    cols = list(range(5, 26))
    out = []
    for i in cols:
        early = []
        late = []
        for v in test_groups.values():
            early += [r[i] for r in v[:30]]
            late += [r[i] for r in v[-30:]]
        me = sum(early) / len(early)
        ml = sum(late) / len(late)
        rel = abs(ml - me) / max(abs(me), 1e-9) * 100.0
        out.append({"sensor": i - 4, "early_mean": round(me, 4),
                    "late_mean": round(ml, 4), "change_pct": round(rel, 2)})
    top = max(out, key=lambda x: x["change_pct"])
    return {"sensors_checked": len(out), "top_drift": top,
            "train_units": len(train_groups), "test_units": len(test_groups)}


def adversarial(model, test_groups, true_rul):
    """Freeze the highest-weight sensor at its first-cycle value for every test unit."""
    raw_w = [abs(model["w"][j]) for j in range(len(model["cols"]))]
    idx_in_cols = max(range(len(model["cols"])), key=lambda j: raw_w[j])
    col = model["cols"][idx_in_cols]
    preds = []
    for u in sorted(test_groups):
        v = test_groups[u]
        frozen = v[0][col]
        mod = [list(r) for r in v]
        for r in mod:
            r[col] = frozen
        preds.append(predict(model, mod))
    errs = [p - a for p, a in zip(preds, true_rul)]
    rmse_frozen = math.sqrt(sum(e * e for e in errs) / len(errs))
    base = [predict(model, test_groups[u]) for u in sorted(test_groups)]
    base_errs = [p - a for p, a in zip(base, true_rul)]
    rmse_base = math.sqrt(sum(e * e for e in base_errs) / len(base_errs))
    return {"sensor_frozen": col - 4, "rmse_base": round(rmse_base, 2),
            "rmse_frozen": round(rmse_frozen, 2),
            "rmse_change": round(rmse_frozen - rmse_base, 2),
            "passed": rmse_frozen > rmse_base}
