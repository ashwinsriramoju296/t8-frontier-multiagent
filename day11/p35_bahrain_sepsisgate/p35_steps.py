def build(prov, ev, dr, adv, price):
    early = [x for x in ev["per_stay"] if x["outcome"] == "early"]
    return [
        {"role": "Research", "input": "Bahrain hospital ward early-warning brief",
         "action": "Pick the real sepsis challenge training slice and state the score rule",
         "output": {"dataset": prov["name"], "licence": prov["licence"], "url": prov["url"],
                    "rule": ("SIRS+MAP score 0-5: HR>90, Temp>38 or <36, Resp>20, "
                             "WBC>12 or <4, MAP<65; alarm at score >= %d for 2 consecutive hours"
                             % ev["alarm_score"]),
                    "lead_target_h": ev["lead_target_h"]}, "status": "ok"},
        {"role": "Data", "input": "training_setA p000001-p000060 PSV files",
         "action": "Load real hourly vitals and labels, forward-fill only within each stay",
         "output": {"stays": prov["stays"], "rows": prov["rows"],
                    "sepsis_stays": prov["sepsis_stays"],
                    "non_sepsis_hours": ev["non_sepsis_hours"],
                    "pulled_utc": prov["pulled_utc"]}, "status": "ok"},
        {"role": "Model", "input": "%d stays, %d hourly rows" % (ev["stays"], ev["hours"]),
         "action": "Score every hour and run the alarm gate against the labelled onset",
         "output": {"septic_stays": ev["septic_stays"], "detected_early": ev["detected_early"],
                    "missed": ev["missed"], "missed_late": ev["missed_late"],
                    "lead_mean_hours": ev["lead_mean_hours"],
                    "lead_median_hours": ev["lead_median_hours"],
                    "lead_min_hours": ev["lead_min_hours"],
                    "lead_max_hours": ev["lead_max_hours"], "early_6h": ev["early_6h"],
                    "false_alarm_rate": ev["false_alarm_rate"],
                    "false_alarm_stays": ev["false_alarm_stays"],
                    "early_stays": [{"stay": x["stay"], "alarm_hour": x["alarm_hour"],
                                     "onset_hour": x["onset_hour"], "lead_hours": x["lead_hours"]}
                                    for x in early]}, "status": "ok"},
        {"role": "Build", "input": "Per-stay score, alarm hour and lead time",
         "action": "Build SEPSISGATE-BH payload (schema v1, BHD)",
         "output": {"schema": "sepsisgate_bh.v1", "site": "Bahrain ward pilot",
                    "alarm_score": ev["alarm_score"],
                    "action": ("Ward alarm at score >= %d for 2 consecutive hours; %d of %d septic stays alarmed early, "
                               "mean lead %s h, false alarm rate %.2f%% of non-sepsis hours"
                               % (ev["alarm_score"], ev["detected_early"], ev["septic_stays"],
                                  ev["lead_mean_hours"], ev["false_alarm_rate"] * 100)),
                    "price": price}, "status": "ok"},
        {"role": "Observe", "input": "Gate results, AUROC, drift split and normal-stay check",
         "action": "Run a second metric, a stay-order drift check and an adversarial check",
         "output": {"second_metric": "auroc=%.4f on hourly SIRS+MAP score" % ev["auroc"],
                    "drift": dr, "adversarial": adv}, "status": "ok"},
        {"role": "Creative", "input": "Lead time, false alarm rate and threshold",
         "action": "Write one ward-desk line",
         "output": ("SEPSISGATE-BH: %d of %d septic stays alarmed early at SIRS+MAP >= %d, "
                    "mean lead %.1f h (median %.0f h), %d early by >= %d h; false alarm rate %.2f%%."
                    % (ev["detected_early"], ev["septic_stays"], ev["alarm_score"],
                       ev["lead_mean_hours"], ev["lead_median_hours"], ev["early_6h"],
                       ev["lead_target_h"], ev["false_alarm_rate"] * 100)), "status": "ok"},
    ]
