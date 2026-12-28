def build(prov, rows, ev, bt, price):
    return [
        {"role": "Research", "input": "Kuwait utility demand brief", "action": "Pick a public annual indicator and state rule",
         "output": {"dataset": prov["name"], "licence": prov["licence"], "rows": prov["rows"],
                    "rule": "5-year CAGR >= 2% GROWTH, <= -1% DECLINE, else FLAT"}, "status": "ok"},
        {"role": "Data", "input": "World Bank JSON, KWT, EG.USE.ELEC.KH.PC", "action": "Load non-null annual rows and sort",
         "output": {"rows": ev["rows"], "first_year": ev["first_year"], "last_year": ev["last_year"],
                    "missing_years": ev["missing_years"], "pulled_utc": prov["pulled_utc"]}, "status": "ok"},
        {"role": "Model", "input": "%d rows, kWh per capita" % ev["rows"], "action": "Compute CAGR, linear fit and holdout backtest",
         "output": {"state": ev["state"], "cagr_5y_pct": ev["cagr_5y_pct"],
                    "cagr_all_pct": ev["cagr_all_pct"], "latest_year": ev["last_year"],
                    "latest_value": ev["latest_value"], "selected_model": ev["selected_model"],
                    "forecast_next_year": ev["forecast_next_year"],
                    "linear_next_year": ev["linear_next_year"], "backtest": ev["backtest"]}, "status": "ok"},
        {"role": "Build", "input": "Trend state and forecast", "action": "Build GRIDWATCH-KW payload (schema v1, KWD)",
         "output": {"schema": "gridwatch_kw.v1", "site": "Kuwait national grid", "state": ev["state"],
                    "forecast_next_year": ev["forecast_next_year"],
                    "action": "Plan on the %s %s forecast; base %.0f kWh/capita in %d"
                              % (ev["state"], ev["selected_model"], ev["latest_value"], ev["last_year"]),
                    "price": price}, "status": "ok"},
        {"role": "Observe", "input": "Raw rows and holdout test", "action": "Check coverage, gaps and error against naive",
         "output": {"missing_year_count": len(ev["missing_years"]),
                    "coverage_pct": round(ev["rows"] / (ev["last_year"] - ev["first_year"] + 1) * 100, 2),
                    "backtest_year": bt["year"], "linear_err_pct": bt["linear_err_pct"],
                    "naive_err_pct": bt["naive_err_pct"]},
         "status": "warn" if ev["missing_years"] else "ok"},
        {"role": "Creative", "input": "Latest value and forecast", "action": "Write one planning-desk line",
         "output": ("GRIDWATCH-KW: Kuwait %.0f kWh/capita in %d, %s (5y CAGR %+.2f%%); "
                    "%s forecast %.0f; holdout %d linear %.2f%% vs naive %.2f%%."
                    % (ev["latest_value"], ev["last_year"], ev["state"], ev["cagr_5y_pct"],
                       ev["selected_model"], ev["forecast_next_year"], bt["year"],
                       bt["linear_err_pct"], bt["naive_err_pct"])), "status": "ok"},
    ]
