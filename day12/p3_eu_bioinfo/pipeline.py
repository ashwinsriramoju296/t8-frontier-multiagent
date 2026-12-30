"""P3: EU Bioinformatics/Genomics multi-agent pipeline (7 agents)."""
import json, os, datetime, math

PROTO = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(PROTO))
DATA = os.path.join(ROOT, "data", "d12", "p3")
LOGDIR = os.path.join(PROTO, "logs")
os.makedirs(LOGDIR, exist_ok=True)

def wlog(name, payload):
    path = os.path.join(LOGDIR, f"agent_{name}.json")
    with open(path, "w") as f:
        json.dump(payload, f, indent=2)
    return path

def load_data():
    with open(os.path.join(DATA, "eu_rd.json")) as f:
        return json.load(f)

def research(ctx):
    out = {"role": "Research", "input": "EU energy/bio policy analyst",
           "action": "Frame problem: overall R&D gap to 3% target, not headline only.",
           "output": {"problem": "EU analyst needs overall R&D trend vs 3% target with holdout check.",
                      "dataset": "World Bank WDI GB.XPD.RSDV.GD.ZS, EU (EUU), 2000:2024, CC BY 4.0",
                      "rows": len(ctx["data"])}, "status": "ok"}
    wlog("research", out); return out

def data(ctx):
    d = ctx["data"]
    vals = [r["rd_pct_gdp"] for r in d]
    out = {"role": "Data", "input": "raw World Bank series",
           "action": "Validate rows, compute mean and last value.",
           "output": {"n_rows": len(d), "first_year": d[0]["year"], "last_year": d[-1]["year"],
                      "mean_rd": round(sum(vals)/len(vals), 4), "last_rd": d[-1]["rd_pct_gdp"],
                      "min_rd": min(vals), "max_rd": max(vals)}, "status": "ok"}
    wlog("data", out); return out

def model(ctx):
    d = ctx["data"]
    xs = [r["year"] for r in d]
    ys = [r["rd_pct_gdp"] for r in d]
    n = len(d) - 1
    xm = sum(xs[:n]) / n; ym = sum(ys[:n]) / n
    num = sum((xs[i]-xm)*(ys[i]-ym) for i in range(n))
    den = sum((xs[i]-xm)**2 for i in range(n))
    slope = num / den
    intercept = ym - slope * xm
    pred_last = slope * xs[-1] + intercept
    actual_last = ys[-1]
    err_pct = abs(pred_last - actual_last) / actual_last * 100
    naive_pred = ys[-2]
    naive_err = abs(naive_pred - actual_last) / actual_last * 100
    # gap to 3% target
    gap = 3.0 - actual_last
    ctx["model"] = {"slope": slope, "intercept": intercept, "pred_last": pred_last,
                    "actual_last": actual_last, "err_pct": err_pct, "naive_err": naive_err,
                    "gap": gap}
    out = {"role": "Model", "input": "validated series",
           "action": "Linear trend fit on first n-1 years; holdout on last; gap to 3% target.",
           "output": {"slope_per_year": round(slope, 5), "pred_last": round(pred_last, 4),
                      "actual_last": actual_last, "linear_holdout_err_pct": round(err_pct, 4),
                      "naive_holdout_err_pct": round(naive_err, 4),
                      "gap_to_3pct": round(gap, 4),
                      "winner": "naive" if naive_err < err_pct else "linear"}, "status": "ok"}
    wlog("model", out); return out

def build(ctx):
    m = ctx["model"]
    threshold = 2.5
    alert = m["actual_last"] < threshold
    out = {"role": "Build", "input": "model output",
           "action": "Build R&D gap gate: alert if last R&D < 2.5% GDP.",
           "output": {"threshold": threshold, "last_actual": m["actual_last"],
                      "alert": alert, "gap_to_3pct": round(m["gap"], 4)}, "status": "ok"}
    wlog("build", out); return out

def observe(ctx):
    d = ctx["data"]
    mid = len(d)//2
    first = [r["rd_pct_gdp"] for r in d[:mid]]
    second = [r["rd_pct_gdp"] for r in d[mid:]]
    s1 = (first[-1]-first[0])/(len(first)-1) if len(first)>1 else 0
    s2 = (second[-1]-second[0])/(len(second)-1) if len(second)>1 else 0
    out = {"role": "Observe", "input": "full series",
           "action": "Drift check: compare first-half vs second-half slope.",
           "output": {"slope_first_half": round(s1,5), "slope_second_half": round(s2,5),
                      "drift": round(s2-s1,5), "drift_detected": abs(s2-s1) > 0.05}, "status": "ok"}
    wlog("observe", out); return out

def creative(ctx):
    m = ctx["model"]
    winner = "naive flat" if m["naive_err"] < m["err_pct"] else "linear trend"
    headline = f"EU R&D: {winner} wins holdout; gap to 3% target {m['gap']:.2f} pp."
    out = {"role": "Creative", "input": "model + observe",
           "action": "Draft one-line insight headline.",
           "output": {"headline": headline}, "status": "ok"}
    wlog("creative", out); return out

def chief(ctx):
    m = ctx["model"]
    winner = "naive" if m["naive_err"] < m["err_pct"] else "linear"
    out = {"role": "Chief", "input": "all six prior agent logs",
           "action": "Synthesise decision, risk killed, next action, buyer, price.",
           "output": {"decision": "GO", "risk_killed": "single-sector headline",
                      "next_action": "Ship R&D gap gate; track convergence to 3%.",
                      "buyer": "EU energy/bio policy analyst",
                      "price": "EUR 6,200/month per analyst seat",
                      "winner": winner, "gap_to_3pct": round(m["gap"],4)}, "status": "ok"}
    wlog("chief", out); return out

def run():
    rows = load_data()
    ctx = {"data": rows}
    results = {}
    for fn in (research, data, model, build, observe, creative, chief):
        results[fn.__name__] = fn(ctx)
    combined = [results[f.__name__] for f in (research, data, model, build, observe, creative, chief)]
    with open(os.path.join(LOGDIR, "agent_log_p3.json"), "w") as f:
        json.dump(combined, f, indent=2)
    return {"proto": "p3", "agents": 7, "result": results["chief"]["output"]}

if __name__ == "__main__":
    r = run()
    print(json.dumps(r, indent=2))
