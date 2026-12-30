"""P2: Bahrain Bio-Instrumentation multi-agent pipeline (7 agents)."""
import json, os, datetime, math

PROTO = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(PROTO))
DATA = os.path.join(ROOT, "data", "d12", "p2")
LOGDIR = os.path.join(PROTO, "logs")
os.makedirs(LOGDIR, exist_ok=True)

def wlog(name, payload):
    path = os.path.join(LOGDIR, f"agent_{name}.json")
    with open(path, "w") as f:
        json.dump(payload, f, indent=2)
    return path

def load_data():
    with open(os.path.join(DATA, "manama_weather.json")) as f:
        return json.load(f)

def research(ctx):
    out = {"role": "Research", "input": "Bahrain ground-ops shift lead",
           "action": "Frame problem: heat, wind and rain stop-work windows, not heat only.",
           "output": {"problem": "Bahrain ground-ops shift lead needs heat, wind and rain stop-work windows.",
                      "dataset": "Open-Meteo archive Manama 26.0667N 50.5577E, 2025-11-01..2025-12-20, CC BY 4.0",
                      "rows": len(ctx["data"])}, "status": "ok"}
    wlog("research", out); return out

def data(ctx):
    d = ctx["data"]
    out = {"role": "Data", "input": "raw weather series",
           "action": "Validate rows, compute counts and peaks.",
           "output": {"n_rows": len(d),
                      "max_tmax": max(r["tmax"] for r in d),
                      "max_wind": max(r["wind"] for r in d),
                      "total_precip": round(sum(r["precip"] for r in d), 2),
                      "mean_rh": round(sum(r["rh"] for r in d)/len(d), 2)}, "status": "ok"}
    wlog("data", out); return out

def model(ctx):
    d = ctx["data"]
    heat = [r for r in d if r["tmax"] >= 38]
    wind = [r for r in d if r["wind"] >= 40]
    rain = [r for r in d if r["precip"] >= 5]
    hazard_days = set()
    for r in heat: hazard_days.add(r["date"])
    for r in wind: hazard_days.add(r["date"])
    for r in rain: hazard_days.add(r["date"])
    ctx["model"] = {"heat": len(heat), "wind": len(wind), "rain": len(rain),
                    "hazard": len(hazard_days), "n": len(d)}
    out = {"role": "Model", "input": "validated weather",
           "action": "Threshold model: heat>=38, wind>=40, rain>=5; union of hazard days.",
           "output": {"heat_days": len(heat), "wind_days": len(wind), "rain_days": len(rain),
                      "hazard_days": len(hazard_days), "total_days": len(d)}, "status": "ok"}
    wlog("model", out); return out

def build(ctx):
    m = ctx["model"]
    # alert if any hazard; peak hazard check
    out = {"role": "Build", "input": "model output",
           "action": "Build stop-work gate: WATCH if hazard day, else GO.",
           "output": {"watch_days": m["hazard"], "go_days": m["n"] - m["hazard"],
                      "gate": "WATCH on heat/wind/rain thresholds"}, "status": "ok"}
    wlog("build", out); return out

def observe(ctx):
    d = ctx["data"]
    # second metric: consecutive hazard streak
    streak = 0; maxstreak = 0
    for r in d:
        ish = r["tmax"] >= 38 or r["wind"] >= 40 or r["precip"] >= 5
        streak = streak + 1 if ish else 0
        maxstreak = max(maxstreak, streak)
    out = {"role": "Observe", "input": "full series",
           "action": "Drift check: longest consecutive hazard streak.",
           "output": {"max_consecutive_hazard": maxstreak}, "status": "ok"}
    wlog("observe", out); return out

def creative(ctx):
    m = ctx["model"]
    headline = f"Bahrain: {m['hazard']} of {m['n']} hazard days, {m['wind']} wind + {m['rain']} rain beyond heat."
    out = {"role": "Creative", "input": "model + observe",
           "action": "Draft one-line insight headline.",
           "output": {"headline": headline}, "status": "ok"}
    wlog("creative", out); return out

def chief(ctx):
    m = ctx["model"]
    out = {"role": "Chief", "input": "all six prior agent logs",
           "action": "Synthesise decision, risk killed, next action, buyer, price.",
           "output": {"decision": "GO", "risk_killed": "heat-only alert",
                      "next_action": "Ship multi-hazard gate; add humidity if drift rises.",
                      "buyer": "Bahrain ground-ops shift lead",
                      "price": "BHD 2,600/month per ground-ops station",
                      "hazard_days": m["hazard"]}, "status": "ok"}
    wlog("chief", out); return out

def run():
    rows = load_data()
    ctx = {"data": rows}
    results = {}
    for fn in (research, data, model, build, observe, creative, chief):
        results[fn.__name__] = fn(ctx)
    combined = [results[f.__name__] for f in (research, data, model, build, observe, creative, chief)]
    with open(os.path.join(LOGDIR, "agent_log_p2.json"), "w") as f:
        json.dump(combined, f, indent=2)
    return {"proto": "p2", "agents": 7, "result": results["chief"]["output"]}

if __name__ == "__main__":
    r = run()
    print(json.dumps(r, indent=2))
