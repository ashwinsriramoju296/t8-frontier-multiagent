"""P1: Kuwait Medical-AI multi-agent pipeline (7 agents)."""
import json, os, datetime, math

PROTO = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(PROTO))
DATA = os.path.join(ROOT, "data", "d12", "p1")
LOGDIR = os.path.join(PROTO, "logs")
os.makedirs(LOGDIR, exist_ok=True)

def wlog(name, payload):
    path = os.path.join(LOGDIR, f"agent_{name}.json")
    with open(path, "w") as f:
        json.dump(payload, f, indent=2)
    return path

def load_data():
    with open(os.path.join(DATA, "kuwait_beds.json")) as f:
        return json.load(f)

# --- Agent 1: Research ---
def research(ctx):
    out = {
        "role": "Research",
        "input": "Kuwait hospital-capacity planning desk",
        "action": "Frame problem: track hospital beds per 1,000 over time and alert on capacity drift.",
        "output": {
            "problem": "Kuwait capacity planner needs per-capita bed trend with a holdout check.",
            "dataset": "World Bank WDI SH.MED.BEDS.ZS, Kuwait, 2000:2024, CC BY 4.0",
            "rows": len(ctx["data"]),
        },
        "status": "ok",
    }
    wlog("research", out)
    return out

# --- Agent 2: Data ---
def data(ctx):
    d = ctx["data"]
    vals = [r["beds_per_1000"] for r in d]
    out = {
        "role": "Data",
        "input": "raw World Bank series",
        "action": "Validate rows, compute mean and last value.",
        "output": {
            "n_rows": len(d),
            "first_year": d[0]["year"],
            "last_year": d[-1]["year"],
            "mean_beds": round(sum(vals)/len(vals), 4),
            "last_beds": d[-1]["beds_per_1000"],
            "min_beds": min(vals),
            "max_beds": max(vals),
        },
        "status": "ok",
    }
    wlog("data", out)
    return out

# --- Agent 3: Model ---
def model(ctx):
    d = ctx["data"]
    xs = [r["year"] for r in d]
    ys = [r["beds_per_1000"] for r in d]
    # linear fit on all but last, predict last
    n = len(d) - 1
    xm = sum(xs[:n]) / n
    ym = sum(ys[:n]) / n
    num = sum((xs[i]-xm)*(ys[i]-ym) for i in range(n))
    den = sum((xs[i]-xm)**2 for i in range(n))
    slope = num / den
    intercept = ym - slope * xm
    pred_last = slope * xs[-1] + intercept
    actual_last = ys[-1]
    err_pct = abs(pred_last - actual_last) / actual_last * 100
    # naive (flat) baseline
    naive_pred = ys[-2]
    naive_err = abs(naive_pred - actual_last) / actual_last * 100
    ctx["model"] = {"slope": slope, "intercept": intercept, "pred_last": pred_last,
                    "actual_last": actual_last, "err_pct": err_pct, "naive_err": naive_err}
    out = {
        "role": "Model",
        "input": "validated series",
        "action": "Linear trend fit on first n-1 years; holdout on last year; compare to naive flat.",
        "output": {
            "slope_per_year": round(slope, 5),
            "pred_last": round(pred_last, 4),
            "actual_last": actual_last,
            "linear_holdout_err_pct": round(err_pct, 4),
            "naive_holdout_err_pct": round(naive_err, 4),
            "winner": "naive" if naive_err < err_pct else "linear",
        },
        "status": "ok",
    }
    wlog("model", out)
    return out

# --- Agent 4: Build ---
def build(ctx):
    m = ctx["model"]
    last = m["actual_last"]
    # gate: alert if last < fitted curve - 5%
    fitted = m["intercept"] + m["slope"] * (ctx["data"][-1]["year"])
    threshold = fitted * 0.95
    alert = last < threshold
    out = {
        "role": "Build",
        "input": "model output",
        "action": "Build capacity-drift gate: alert if last beds < fitted curve -5%.",
        "output": {
            "fitted_last": round(fitted, 4),
            "threshold": round(threshold, 4),
            "last_actual": last,
            "alert": alert,
        },
        "status": "ok",
    }
    wlog("build", out)
    return out

# --- Agent 5: Observe ---
def observe(ctx):
    d = ctx["data"]
    mid = len(d) // 2
    first = [r["beds_per_1000"] for r in d[:mid]]
    second = [r["beds_per_1000"] for r in d[mid:]]
    slope_first = (first[-1]-first[0])/(len(first)-1) if len(first)>1 else 0
    slope_second = (second[-1]-second[0])/(len(second)-1) if len(second)>1 else 0
    drift = slope_second - slope_first
    out = {
        "role": "Observe",
        "input": "full series",
        "action": "Drift check: compare first-half vs second-half slope.",
        "output": {
            "slope_first_half": round(slope_first, 5),
            "slope_second_half": round(slope_second, 5),
            "drift": round(drift, 5),
            "drift_detected": abs(drift) > 0.05,
        },
        "status": "ok",
    }
    wlog("observe", out)
    return out

# --- Agent 6: Creative ---
def creative(ctx):
    m = ctx["model"]
    winner = "naive flat" if m["naive_err"] < m["err_pct"] else "linear trend"
    headline = f"Kuwait beds: {winner} wins holdout ({min(m['naive_err'], m['err_pct']):.2f}% vs {max(m['naive_err'], m['err_pct']):.2f}%)."
    out = {
        "role": "Creative",
        "input": "model + observe",
        "action": "Draft one-line insight headline.",
        "output": {"headline": headline},
        "status": "ok",
    }
    wlog("creative", out)
    return out

# --- Agent 7: Chief ---
def chief(ctx):
    m = ctx["model"]
    winner = "naive" if m["naive_err"] < m["err_pct"] else "linear"
    decision = "GO"
    risk_killed = "linear-trend forecast" if winner == "naive" else "flat baseline"
    next_action = "Ship naive baseline as capacity alert; revisit linear if drift flips."
    out = {
        "role": "Chief",
        "input": "all six prior agent logs",
        "action": "Synthesise decision, risk killed, next action, buyer, price.",
        "output": {
            "decision": decision,
            "risk_killed": risk_killed,
            "next_action": next_action,
            "buyer": "Kuwait hospital-capacity planning desk",
            "price": "KWD 3,800/month per planning desk",
            "winner": winner,
        },
        "status": "ok",
    }
    wlog("chief", out)
    return out

def run():
    rows = load_data()
    ctx = {"data": rows}
    results = {}
    for fn in (research, data, model, build, observe, creative, chief):
        results[fn.__name__] = fn(ctx)
    # combined log for compatibility
    combined = [results[f.__name__] for f in (research, data, model, build, observe, creative, chief)]
    with open(os.path.join(LOGDIR, "agent_log_p1.json"), "w") as f:
        json.dump(combined, f, indent=2)
    return {"proto": "p1", "agents": 7, "result": results["chief"]["output"]}

if __name__ == "__main__":
    r = run()
    print(json.dumps(r, indent=2))
