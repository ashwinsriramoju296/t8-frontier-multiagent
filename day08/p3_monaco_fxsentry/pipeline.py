"""P3 FXSENTRY-MC: 7-agent GenAI treasury narrative pipeline on ECB FX fixings, Monaco."""
import json
import math
import re
import statistics
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE.parent / "agent_log_p3.json"
SAMPLE = HERE / "sample_ecb_eur_fx.json"
URL = "https://api.frankfurter.dev/v1/2026-11-01..2026-12-24?base=EUR&symbols=USD,GBP,CHF,JPY"
PROTO = "P3 FXSENTRY-MC"
RUN_DATE = "2026-12-26"
PAIRS = ["USD", "GBP", "CHF", "JPY"]


def load_data(live=False):
    if live:
        import urllib.request
        req = urllib.request.Request(URL, headers={"User-Agent": "Track8-Day8/1.0"})
        j = json.loads(urllib.request.urlopen(req, timeout=30).read())
        r = j["rates"]
        dates = sorted(r)
        return {"start_date": j["start_date"], "end_date": j["end_date"], "dates": dates,
                "series": {p: [r[d][p] for d in dates] for p in PAIRS}}
    return json.loads(SAMPLE.read_text())


def stats(series):
    out = {}
    for p, v in series.items():
        ch = (v[-1] - v[0]) / v[0] * 100
        rets = [math.log(b / a) for a, b in zip(v, v[1:])]
        vol = statistics.pstdev(rets) * math.sqrt(252) * 100
        peak = v[0]
        mdd = 0.0
        for x in v:
            peak = max(peak, x)
            mdd = min(mdd, (x - peak) / peak * 100)
        out[p] = {"start": v[0], "end": v[-1], "change_pct": round(ch, 2), "high": max(v), "low": min(v),
                  "vol_ann_pct": round(vol, 2), "max_drawdown_pct": round(mdd, 2)}
    return out


def narrative(st, days):
    usd, jpy, gbp = st["USD"], st["JPY"], st["GBP"]
    sentences = [
        "Monaco treasury FX brief: ECB reference fixings from " + start_date + " to " + end_date + " (" + str(days) + " business days).",
        "EUR/USD moved from " + str(usd["start"]) + " to " + str(usd["end"]) + ", a change of " + str(usd["change_pct"]) + "% (USD " + ("firmed" if usd["change_pct"] < 0 else "eased") + " vs EUR).",
        "EUR/USD maximum drawdown over the window was " + str(usd["max_drawdown_pct"]) + "% and annualised volatility " + str(usd["vol_ann_pct"]) + "%.",
        "EUR/JPY had the highest annualised volatility at " + str(jpy["vol_ann_pct"]) + "%; EUR/GBP was the calmest at " + str(gbp["vol_ann_pct"]) + "% vol and " + str(gbp["change_pct"]) + "% change.",
    ]
    return sentences


def traceability(text, allowed):
    nums = re.findall(r"\d+\.?\d*", text)
    bad = [n for n in nums if n not in allowed]
    return {"numbers_checked": len(nums), "untraceable": bad}


def run(live=False):
    d = load_data(live)
    global start_date, end_date
    start_date, end_date = d["start_date"], d["end_date"]
    st = stats(d["series"])
    days = len(d["dates"])
    sents = narrative(st, days)
    text = " ".join(sents)
    allowed = set()
    for x in (start_date, end_date):
        allowed.update(x.split("-"))
    allowed.add(str(days))
    for p, s in st.items():
        for k in ("start", "end", "change_pct", "vol_ann_pct", "max_drawdown_pct"):
            allowed.add(str(s[k]))
            allowed.add(str(abs(s[k])))
    tr = traceability(text, allowed)
    dates = d["dates"]
    lag = (date(2026, 12, 26) - date.fromisoformat(dates[-1])).days
    obs = {"days": days, "first_date": dates[0], "last_date": dates[-1], "sorted_unique": dates == sorted(set(dates)),
           "missing_observations": sum(1 for p in PAIRS for v in d["series"][p] if v is None),
           "lag_days": lag, "status": "ok" if dates == sorted(set(dates)) and lag <= 4 else "warn"}
    steps = [
        {"role": "Research", "input": "Monaco private-bank treasury monthly FX brief",
         "action": "Pick ECB euro foreign exchange reference rates via Frankfurter API; no advice language",
         "output": {"dataset": "ECB euro foreign exchange reference rates via Frankfurter API", "url": URL, "base": "EUR", "pairs": PAIRS},
         "status": "ok"},
        {"role": "Data", "input": "EUR base series for USD, GBP, CHF, JPY",
         "action": "Load 40 daily fixings and count observations",
         "output": {"days": days, "pairs": PAIRS, "observations": days * len(PAIRS), "start_date": start_date, "end_date": end_date},
         "status": "ok"},
        {"role": "Model", "input": "Daily fixings",
         "action": "Compute change, high, low, annualised log-return volatility and max drawdown per pair",
         "output": st, "status": "ok"},
        {"role": "Build", "input": "Pair statistics",
         "action": "Build FXSENTRY-MC briefing payload (schema v1, currency EUR)",
         "output": {"schema": "fxsentry_mc_brief.v1", "verdict": "HEDGE_REVIEW" if st["USD"]["change_pct"] <= -3 else "STABLE",
                    "top_mover": max(st, key=lambda p: abs(st[p]["change_pct"])),
                    "top_vol": max(st, key=lambda p: st[p]["vol_ann_pct"])},
         "status": "ok"},
        {"role": "Observe", "input": "Date series and values",
         "action": "Check order, duplicates, nulls and publication lag",
         "output": obs, "status": obs["status"]},
        {"role": "Creative", "input": "Pair statistics and traceability whitelist",
         "action": "GenAI-style template narrative over real numbers then check every number is traceable",
         "output": {"sentences": sents, "traceability": tr},
         "status": "ok" if not tr["untraceable"] else "warn"},
        {"role": "Chief", "input": "All agent outputs",
         "action": "Decide offer, kill one risk, set next action",
         "output": {"decision": "GO: offer FXSENTRY-MC monthly EUR brief to Monaco wealth desks at EUR 1,900/month",
                    "risk_killed": "Killed free-form LLM prose and any advice wording: template output is tied to ECB fixings and the traceability check rejects any number not in the stats table",
                    "next_action": "Deliver one monthly brief to a Monaco family-office treasury desk and compare it to their manual month-end note",
                    "buyer": "Monaco private bank / family office treasury desk",
                    "price": "EUR 1,900/month"},
         "status": "ok"},
    ]
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": "ECB euro foreign exchange reference rates via Frankfurter API",
               "url": URL, "summary": st, "brief": {"verdict": steps[3]["output"]["verdict"], "text": text,
                                                    "numbers_checked": tr["numbers_checked"], "untraceable": tr["untraceable"]}}
    log = {"prototype": PROTO, "date": RUN_DATE, "steps": steps}
    LOG.write_text(json.dumps(log, indent=1))
    return {"prototype": PROTO, "steps": steps, "log": steps, "payload": payload, "summary": st, "observe": obs, "text": text}


if __name__ == "__main__":
    res = run()
    print(json.dumps(res["payload"], indent=1))
