def build(prov, ev, dr, adv, price):
    sample = sorted(ev["per_cell"], key=lambda x: x["health_latest"])[:3]
    alert_ids = [x["cell_id"] for x in ev["per_cell"] if x["alarm_cycle"] is not None]
    return [
        {"role": "Research", "input": "Kuwait EV fleet warranty brief",
         "action": "Pick the real cell cycle dataset and state the gate rule",
         "output": {"dataset": prov["name"], "licence": prov["licence"],
                    "url": prov["url"], "fetch_url": prov["fetch_url"],
                    "canonical_error": prov["canonical_error"],
                    "rule": ("calibrate linear fade on cycles 2..%d; alarm when measured "
                             "capacity < fitted curve - %.0f%% of early reference; "
                             "warranty end at %.2f Ah (80%% of %.1f Ah nominal)"
                             % (ev["cal_end"], ev["margin_pct"] * 100,
                                ev["eol_ah"], ev["nominal_ah"]))}, "status": "ok"},
        {"role": "Data", "input": "ev_cycles.csv from Severson et al. cycles.jsonl",
         "action": "Load real discharge capacity per cell, drop cycle 0 and 1, apply quality filter",
         "output": {"rows_fetched": prov["rows"], "cells_in_catalog": prov["cells_in_catalog"],
                    "cells_monitored": ev["cells_monitored"],
                    "quality_rule": "cycles >= 100 after cycle 1; early reference 0.9-1.2 Ah; max <= 1.2 Ah",
                    "pulled_utc": prov["pulled_utc"]}, "status": "ok"},
        {"role": "Model", "input": "%d monitored cells, Ah per cycle" % ev["cells_monitored"],
         "action": "Fit linear fade per cell on cycles 2..100 and run the margin gate",
         "output": {"cells_monitored": ev["cells_monitored"], "alerts": ev["alerts"],
                    "hits": ev["hits"], "missed_eol": ev["missed_eol"],
                    "false_alarms": ev["false_alarms"], "threshold_ah": ev["eol_ah"],
                    "threshold_soh": ev["soh_threshold"], "margin_pct": ev["margin_pct"],
                    "lead_cycles_median": ev["lead_cycles_median"],
                    "lead_cycles_min": ev["lead_cycles_min"],
                    "lead_cycles_max": ev["lead_cycles_max"]}, "status": "ok"},
        {"role": "Build", "input": "Per-cell health and gate results",
         "action": "Build BATTGATE-KW payload (schema v1, KWD)",
         "output": {"schema": "battgate_kw.v1", "site": "Kuwait EV fleet pilot",
                    "cells_monitored": ev["cells_monitored"], "alerts": ev["alerts"],
                    "below_80_latest": ev["below_80_latest"],
                    "alert_cells": alert_ids[:10], "action":
                    ("Flag %d of %d cells for warranty review; %d cells already below 80%% SOH at last cycle"
                     % (ev["alerts"], ev["cells_monitored"], ev["below_80_latest"])),
                    "price": price}, "status": "ok"},
        {"role": "Observe", "input": "Gate results, drift split and adversarial drop test",
         "action": "Run a second metric, a cell-order drift check and an injected-drop check",
         "output": {"second_metric": "below_80_latest=%d, median_fade_ah_per_100=%.4f"
                    % (ev["below_80_latest"], ev["median_fade_ah_per_100"]),
                    "drift": dr, "adversarial": adv,
                    "worst_health_cells": [{"cell_id": x["cell_id"], "health_latest": x["health_latest"],
                                            "alarm_cycle": x["alarm_cycle"]} for x in sample]},
         "status": "ok"},
        {"role": "Creative", "input": "Alert count, threshold and lead time",
         "action": "Write one warranty-desk line",
         "output": ("BATTGATE-KW: %d of %d EV cells alarmed below the fitted fade curve by a %.0f%% margin "
                    "(80%% SOH threshold %.2f Ah); %d hits, %d misses, %d false alarms, median lead %s cycles."
                    % (ev["alerts"], ev["cells_monitored"], ev["margin_pct"] * 100,
                       ev["eol_ah"], ev["hits"], ev["missed_eol"], ev["false_alarms"],
                       ev["lead_cycles_median"])), "status": "ok"},
    ]
