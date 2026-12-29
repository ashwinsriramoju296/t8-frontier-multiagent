def build(prov, ev, dr, adv, price):
    slots = ev["units"][:8]
    return [
        {"role": "Research", "input": "EU airline fleet maintenance brief",
         "action": "Pick NASA C-MAPSS FD001 and state the maintenance-slot gate",
         "output": {"dataset": prov["name"], "licence": prov["licence"], "url": prov["url"],
                    "rule": ("ridge regression on 15 non-constant sensors plus early and recent "
                             "deltas; RUL cap %.0f; flag unit when predicted RUL <= %.0f cycles; "
                             "slot window = last cycle + predicted RUL +/- %d cycles"
                             % (ev["model"]["rul_cap"], ev["window_cycles"], ev["slot_half"]))},
         "status": "ok"},
        {"role": "Data", "input": "train_FD001.txt, test_FD001.txt, RUL_FD001.txt",
         "action": "Load real 26-column run-to-failure rows and group by engine unit",
         "output": {"train_rows": prov["train_rows"], "test_rows": prov["test_rows"],
                    "test_units": prov["test_units"],
                    "sensors_used": ev["model"]["sensors_used"],
                    "pulled_utc": prov["pulled_utc"]}, "status": "ok"},
        {"role": "Model", "input": "%d train rows, %d test units" % (prov["train_rows"], prov["test_units"]),
         "action": "Fit ridge on all training cycles and score RUL at each test unit last cycle",
         "output": {"test_units": ev["test_units"], "rmse": ev["rmse"], "mae": ev["mae"],
                    "nasa_score": ev["nasa_score"], "max_error_abs": ev["max_error_abs"],
                    "model": ev["model"]}, "status": "ok"},
        {"role": "Build", "input": "Predicted RUL per unit and maintenance window",
         "action": "Build ENGINESLOT-EU payload (schema v1, EUR)",
         "output": {"schema": "engineslot_eu.v1", "site": "EU airline fleet pilot",
                    "window_cycles": ev["window_cycles"],
                    "flagged_units": ev["flagged_units"], "hits": ev["hits"],
                    "false_flags": ev["false_flags"], "missed": ev["missed"],
                    "slot_examples": slots,
                    "action": ("Flag %d of %d units for a maintenance slot within %.0f cycles; "
                               "%d match the true window, %d false flags, %d missed"
                               % (ev["flagged_units"], ev["test_units"], ev["window_cycles"],
                                  ev["hits"], ev["false_flags"], ev["missed"])),
                    "price": price}, "status": "ok"},
        {"role": "Observe", "input": "RUL error, NASA score, sensor drift and frozen-sensor test",
         "action": "Run a second metric, a sensor drift check and an adversarial frozen-sensor check",
         "output": {"second_metric": "nasa_asymmetric_score=%.2f (RMSE %.2f cycles)"
                    % (ev["nasa_score"], ev["rmse"]),
                    "drift": dr, "adversarial": adv}, "status": "ok"},
        {"role": "Creative", "input": "RUL error, flagged units and window",
         "action": "Write one maintenance-control line",
         "output": ("ENGINESLOT-EU: RUL RMSE %.2f cycles (MAE %.2f, NASA score %.1f); "
                    "%d of %d units flagged for a slot within %.0f cycles (%d hits, %d false flags, "
                    "%d missed); top drift sensor %d changed %+.2f%%."
                    % (ev["rmse"], ev["mae"], ev["nasa_score"], ev["flagged_units"],
                       ev["test_units"], ev["window_cycles"], ev["hits"], ev["false_flags"],
                       ev["missed"], dr["top_drift"]["sensor"], dr["top_drift"]["change_pct"])),
         "status": "ok"},
    ]
