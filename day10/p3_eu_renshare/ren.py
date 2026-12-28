"""P3 RENSHARE-EU: EU27 renewable share and the 2030 target gap."""
import itertools, json

TARGET_2030, TARGET_YEAR = 42.5, 2030


def load(path):
    d = json.load(open(path))
    ids, dims = d["id"], d["dimension"]
    labels = {}
    for dim in ids:
        cat = dims[dim]["category"]
        idx = cat["index"]
        if isinstance(idx, list):
            idx = {k: i for i, k in enumerate(idx)}
        labels[dim] = (idx, cat.get("label", {}))
    order = [sorted(labels[dim][0], key=lambda k: labels[dim][0][k]) for dim in ids]
    out = {}
    for flat_i, combo in enumerate(itertools.product(*order)):
        v = d["value"].get(str(flat_i))
        if v is None:
            continue
        rec = dict(zip(ids, combo))
        out.setdefault(rec["nrg_bal"], []).append((int(rec["time"]), float(v)))
    for k in out:
        out[k].sort()
    return out


def cagr_pct(first, last, years):
    if first <= 0 or last <= 0 or years <= 0:
        return None
    return round(((last / first) ** (1.0 / years) - 1.0) * 100.0, 3)


def linear_fit(points):
    n = len(points)
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    mx, my = sum(xs) / n, sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den if den else 0.0
    return slope, my - slope * mx


def evaluate(series):
    if "REN" not in series or len(series["REN"]) < 3:
        return {"decision": "INSUFFICIENT_DATA", "rows": 0}
    ren = series["REN"]
    latest_year, latest = ren[-1]
    first_year, first = ren[0]
    actual = cagr_pct(first, latest, latest_year - first_year)
    gap = round(TARGET_2030 - latest, 3)
    years_left = TARGET_YEAR - latest_year
    required = round(((TARGET_2030 / latest) ** (1.0 / years_left) - 1.0) * 100.0, 3)
    s, b = linear_fit(ren)
    train = [p for p in ren if p[0] <= 2023]
    actual_2024 = dict(ren).get(2024)
    pred_2024 = round(linear_fit(train)[0] * 2024 + linear_fit(train)[1], 2) if train else None
    balances = {bal: {"latest_year": pts[-1][0], "latest": round(pts[-1][1], 3),
                      "rows": len(pts)} for bal, pts in series.items()}
    return {
        "rows": sum(len(v) for v in series.values()), "series": len(series),
        "latest_year": latest_year, "latest": round(latest, 3),
        "first_year": first_year, "first": round(first, 3),
        "actual_cagr_pct": actual, "target_2030": TARGET_2030,
        "gap_pp": gap, "years_left": years_left, "required_cagr_pct": required,
        "linear_2030": round(s * TARGET_YEAR + b, 2),
        "status": "ALERT" if gap > 0 else "ON-TRACK",
        "backtest_2024": {"actual": actual_2024, "linear": pred_2024,
                          "error_pp": round(abs(pred_2024 - actual_2024), 3)
                          if actual_2024 is not None and pred_2024 is not None else None},
        "balances": balances}
