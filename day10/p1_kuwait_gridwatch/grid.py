"""P1 GRIDWATCH-KW: Kuwait per-capita electricity trend and backtest."""
import json


def load(path):
    raw = json.load(open(path))
    rows = [{"year": int(r["date"]), "value": round(float(r["value"]), 2)}
            for r in raw[1] if r.get("value") is not None]
    return sorted(rows, key=lambda r: r["year"])


def cagr_pct(first, last, years):
    if first <= 0 or last <= 0 or years <= 0:
        return None
    return round(((last / first) ** (1.0 / years) - 1.0) * 100.0, 3)


def linear_fit(rows):
    n = len(rows)
    xs = [r["year"] for r in rows]
    ys = [r["value"] for r in rows]
    mx, my = sum(xs) / n, sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den if den else 0.0
    return slope, my - slope * mx


def forecast(rows, year):
    s, b = linear_fit(rows)
    return round(s * year + b, 2)


def backtest(rows, holdout=1):
    train, test = rows[:-holdout], rows[-holdout:]
    out = []
    for row in test:
        lin, naive = forecast(train, row["year"]), train[-1]["value"]
        out.append({"year": row["year"], "actual": row["value"], "linear": lin,
                    "naive": naive,
                    "linear_err_pct": round(abs(lin - row["value"]) / row["value"] * 100, 2),
                    "naive_err_pct": round(abs(naive - row["value"]) / row["value"] * 100, 2)})
    return out


def missing_years(rows):
    have = {r["year"] for r in rows}
    return [y for y in range(rows[0]["year"], rows[-1]["year"] + 1) if y not in have]


def state(cagr5):
    if cagr5 >= 2.0:
        return "GROWTH"
    if cagr5 <= -1.0:
        return "DECLINE"
    return "FLAT"


def evaluate(rows):
    if len(rows) < 3:
        return {"state": "INSUFFICIENT_DATA", "rows": len(rows)}
    latest = rows[-1]
    five = [r for r in rows if r["year"] >= latest["year"] - 5]
    c5 = cagr_pct(five[0]["value"], five[-1]["value"], five[-1]["year"] - five[0]["year"])
    bt = backtest(rows)
    lin_next = forecast(rows, latest["year"] + 1)
    selected = "naive" if bt[0]["naive_err_pct"] < bt[0]["linear_err_pct"] else "linear"
    return {
        "rows": len(rows), "first_year": rows[0]["year"], "last_year": latest["year"],
        "first_value": rows[0]["value"], "latest_value": latest["value"],
        "peak": max(rows, key=lambda r: r["value"]), "low": min(rows, key=lambda r: r["value"]),
        "cagr_5y_pct": c5,
        "cagr_all_pct": cagr_pct(rows[0]["value"], latest["value"], latest["year"] - rows[0]["year"]),
        "state": state(c5), "selected_model": selected,
        "forecast_next_year": latest["value"] if selected == "naive" else lin_next,
        "linear_next_year": lin_next, "backtest": bt, "missing_years": missing_years(rows)}
