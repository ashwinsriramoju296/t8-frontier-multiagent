import weather


def build(prov, rows, ev, price):
    hd = ev["hazard_days"]
    return [
        {"role": "Research", "input": "Bahrain ground-ops brief", "action": "Pick a weather series and state three thresholds",
         "output": {"dataset": prov["name"], "licence": prov["licence"], "rows": prov["rows"],
                    "rules": [{"code": r["code"], "threshold": ">= %s" % r["value"],
                               "points": r["points"]} for r in weather.RULES]}, "status": "ok"},
        {"role": "Data", "input": "Open-Meteo JSON, Manama 26.0667N 50.5577E", "action": "Load daily rows and sort",
         "output": {"rows": len(rows), "first_day": rows[0]["date"], "last_day": rows[-1]["date"],
                    "pulled_utc": prov["pulled_utc"]}, "status": "ok"},
        {"role": "Model", "input": "%d rows, 3 rules" % len(rows), "action": "Score each day 0-7; ALERT 5+, WATCH 2+",
         "output": {"valid_days": ev["valid_days"], "missing_days": ev["missing_days"],
                    "peak_date": ev["peak_date"], "peak_points": ev["peak_points"],
                    "peak_fired": ev["peak_fired"], "peak_state": ev["peak_state"],
                    "hazard_days": hd, "any_hazard_days": ev["any_hazard_days"],
                    "last_state": ev["last_state"], "last_date": ev["last_date"]}, "status": "ok"},
        {"role": "Build", "input": "Daily scores and peak", "action": "Build HEATDECK-BH payload (schema v1, BHD)",
         "output": {"schema": "heatdeck_bh.v1", "site": "Manama, Bahrain airport apron",
                    "decision": ev["peak_state"], "peak": ev["peak_points"], "peak_date": ev["peak_date"],
                    "action": "Move apron work out of the %s window; flag %d hazard days in 50"
                              % (ev["peak_date"], ev["any_hazard_days"]),
                    "price": price}, "status": "ok"},
        {"role": "Observe", "input": "Every raw daily row", "action": "Count nulls and coverage; state fallback",
         "output": {"rows": len(rows), "valid_days": ev["valid_days"],
                    "missing_days": ev["missing_days"],
                    "coverage_pct": round(ev["valid_days"] / len(rows) * 100, 2),
                    "mean_tmax": ev["mean_tmax"], "max_diurnal_range": ev["max_range"],
                    "fallback_status": "INSUFFICIENT_FEED"},
         "status": "ok" if ev["missing_days"] == 0 else "warn"},
        {"role": "Creative", "input": "Peak and hazard counts", "action": "Write one duty-manager line",
         "output": ("HEATDECK-BH: Manama %s to %s, peak %d/7 on %s (%s); %d of %d days carry a hazard "
                    "(HEAT %d, WIND %d, RAIN %d); last day %s."
                    % (rows[0]["date"], rows[-1]["date"], ev["peak_points"], ev["peak_date"],
                       ", ".join(ev["peak_fired"]), ev["any_hazard_days"], ev["valid_days"],
                       hd["HEAT"], hd["WIND"], hd["RAIN"], ev["last_date"])), "status": "ok"},
    ]
