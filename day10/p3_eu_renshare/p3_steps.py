import ren


def build(prov, ev, price):
    b = ev["balances"]
    return [
        {"role": "Research", "input": "EU energy-policy brief", "action": "Pick Eurostat renewable share and state 42.5% 2030 target",
         "output": {"dataset": prov["name"], "licence": prov["licence"], "rows": ev["rows"],
                    "series": ev["series"], "target_2030": ren.TARGET_2030}, "status": "ok"},
        {"role": "Data", "input": "Eurostat nrg_ind_ren, EU27_2020, 2004-2025", "action": "Decode JSON-stat into per-balance series",
         "output": {"rows": ev["rows"], "series": ev["series"], "latest_year": ev["latest_year"],
                    "updated": prov.get("updated"), "pulled_utc": prov["pulled_utc"]}, "status": "ok"},
        {"role": "Model", "input": "%d rows, %d balances" % (ev["rows"], ev["series"]), "action": "Compute CAGRs, linear fit, 2024 holdout",
         "output": {"latest": ev["latest"], "gap_pp": ev["gap_pp"],
                    "actual_cagr_pct": ev["actual_cagr_pct"],
                    "required_cagr_pct": ev["required_cagr_pct"],
                    "linear_2030": ev["linear_2030"], "status": ev["status"],
                    "backtest_2024": ev["backtest_2024"]}, "status": "ok"},
        {"role": "Build", "input": "Gap and pace", "action": "Build RENSHARE-EU payload (schema v1, EUR)",
         "output": {"schema": "renshare_eu.v1", "region": "EU27", "status": ev["status"],
                    "latest": ev["latest"], "gap_pp": ev["gap_pp"],
                    "action": "Close a %.2f pp gap in %d years at %+.2f%%/yr vs %+.2f%%/yr pace"
                              % (ev["gap_pp"], ev["years_left"], ev["required_cagr_pct"],
                                 ev["actual_cagr_pct"]), "price": price}, "status": "ok"},
        {"role": "Observe", "input": "Every decoded value", "action": "Count series and check latest year; state fallback",
         "output": {"series": ev["series"], "rows": ev["rows"], "latest_year": ev["latest_year"],
                    "shortest_series": min(v["rows"] for v in b.values()),
                    "longest_series": max(v["rows"] for v in b.values()),
                    "fallback_status": "INSUFFICIENT_DATA"}, "status": "ok"},
        {"role": "Creative", "input": "Latest share and spreads", "action": "Write one policy line",
         "output": ("RENSHARE-EU: EU27 overall %.3f%% in %d, %.2f pp below 42.5%%; needs %+.2f%%/yr "
                    "for %d years vs %+.2f%%/yr since %d; electricity %.3f%%, heat/cool %.3f%%, "
                    "transport %.3f%% in %d."
                    % (ev["latest"], ev["latest_year"], ev["gap_pp"], ev["required_cagr_pct"],
                       ev["years_left"], ev["actual_cagr_pct"], ev["first_year"],
                       b["REN_ELC"]["latest"], b["REN_HEAT_CL"]["latest"],
                       b["REN_TRA"]["latest"], b["REN_ELC"]["latest_year"])), "status": "ok"},
    ]
