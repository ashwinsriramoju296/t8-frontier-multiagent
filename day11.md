# Track 8 - Day 11 - 2026-12-29 - Frontier Multi-Agent Engineering

Three prototypes, 7 agents each (Research, Data, Model, Build, Observe, Creative, Chief).
**PROTOTYPE** only. Python standard library only. Every number below is printed by
the real code and test run from the fetched data. Each piece writes `agent_log_p<N>.json`
with role, input, action, output and status (all 7 steps status ok). The Chief step
reads the six earlier logs and writes a decision, risk killed, next action, buyer
and price line.

## Run from a fresh clone

```bash
python3 day11/fetch_d11.py        # network: EV battery, PhysioNet sepsis, NASA C-MAPSS
python3 -m unittest discover -s day11/tests -t . -v     # 18 tests
python3 day11/run_all.py          # 3 pipelines + tests
```

Fetch takes about 90 s (three sources fetched in parallel). Raw data is written
under `data/d11/` and is not committed (root `.gitignore` ignores `data/`).
`fetch_d11.py` writes `data/d11/provenance.json` with the exact URL, licence, row
count and UTC pull time for each source.

## Pieces

| # | Prototype | Industry | Country | Price |
|---|---|---|---|---|
| 34 | BATTGATE-KW | 24 Automotive / EV | Kuwait | KWD 3,800 per fleet pilot |
| 35 | SEPSISGATE-BH | 57 Medical AI | Bahrain | BHD 2,600 per ward |
| 36 | ENGINESLOT-EU | 27 Aerospace | EU | EUR 6,200 per fleet |

### P34 BATTGATE-KW - `day11/p34_kuwait_battfade/`
- Dataset: MIT/Stanford/Toyota EV Battery Life dataset, Severson et al. 2019 (CC BY 4.0). Canonical URL: `https://data.matr.io/1/projects/5c48dd2bc625d700019f3204`. Canonical batch CSV returned HTTP 200 text/html (5,095-byte JS landing page, no CSV rows) and the raw `.mat` batches are 1.7-3.2 GB HDF5, so fetch uses the processed metadata mirror of the same named dataset: `https://huggingface.co/datasets/fryabcfry/severson-2019-processed/resolve/main/metadata/severson_processed_metadata.zip?download=true` (cycles.jsonl). Rows: 114,314, cells: 140. Pulled: 2026-12-29T09:14:41Z.
- Gate: cycles 0-1 dropped as formation. Monitor cells with >= 100 cycles, early reference median Q 0.9-1.2 Ah, max Q <= 1.2 Ah (94 cells). Fit linear fade on cycles 2..100. Alarm at first cycle > 100 where capacity < fitted curve - 5% of the cell early reference. Warranty line 0.88 Ah (80% of 1.1 Ah nominal).
- Result: 94 cells monitored, 90 alerts: 79 hits, 2 misses, 10 false alarms; median lead 144 cycles (min 27, max 750). Per-cell health: 81 of 94 cells below 80% SOH at their last cycle. Second metric: median fade -0.0006 Ah per 100 cycles. Drift check (47 vs 47 cells): median fade -0.0007 vs -0.0003 Ah/100 cycles (gap 57.14%), mean latest health gap 0.0008. Adversarial: -0.08 Ah drop at cycle 666 of clean cell FastCharge_000001_CH16 raises an alarm at 666 (passed=true).
- Tests: 6. Thinking skills (5): first principles, systems thinking, calibration, pre-mortem, trade-off analysis.
- Insight: a per-cell fade-residual gate catches 79 of 81 EOL cells before 0.88 Ah with a long median lead; a fleet-average warranty curve would hide early-knee cells. Decision: GO KWD 3,800 per fleet pilot. Risk killed: fleet-average battery health and one fleet warranty date.

### P35 SEPSISGATE-BH - `day11/p35_bahrain_sepsisgate/`
- Dataset: PhysioNet Challenge 2019 Sepsis Early Warning, training set A, first 60 stays p000001-p000060, Open Data Commons Attribution License v1.0. URL: `https://physionet.org/files/challenge-2019/1.0.0/training/training_setA/`. Rows: 2,310, stays: 60, sepsis stays: 11. Pulled: 2026-12-29T09:14:45Z.
- Gate: hourly SIRS+MAP score 0-5 (HR>90, Temp>38 or <36, Resp>20, WBC>12 or <4, MAP<65). Alarm at score >= 3 for 2 consecutive hours. Detection = first alarm before labelled onset hour (ICULOS); false alarm rate = alarm-condition hours with SepsisLabel 0 divided by all SepsisLabel 0 hours.
- Result: 4 of 11 septic stays alarmed early: mean lead 101.5 h, median 79.5 h, min 8 h, max 239 h; all 4 at least 6 h before onset; 7 missed (0 late). False alarm rate 10.89% (240 of 2,204 non-sepsis hours); 16 of 49 non-septic stays alarm. Second metric: hourly score AUROC 0.5535. Drift check (30 vs 30 stays): septic stays 6 vs 5, early detections 2 vs 2, false alarm stays 9 vs 7, mean HR gap 5.54 bpm. Adversarial: all-normal stay scores 0 (no alarm), 3-abnormality stay scores 3 (alarm), passed=true.
- Tests: 6. Thinking skills (5): base rates, decision theory, falsification, information asymmetry, red teaming.
- Insight: the value is the median 79.5 h lead and a visible 10.89% hourly false alarm load, not the 0.5535 AUROC. Decision: GO BHD 2,600 per ward. Risk killed: a silent-ward screen that waits for the onset label.

### P36 ENGINESLOT-EU - `day11/p36_eu_engineslot/`
- Dataset: NASA C-MAPSS FD001 (Saxena et al. 2008), NASA open data, public domain (CC0). URL: `https://data.nasa.gov/docs/legacy/CMAPSSData.zip`. Rows: 20,631 train, 13,096 test, 100 test units with RUL. Pulled: 2026-12-29T09:14:41Z.
- Gate: ridge (L2=1.0) on 15 non-constant sensors plus early delta (current minus first-5-cycle mean) and recent delta (current minus last-5-cycle mean); training RUL capped at 125. Flag a unit when predicted RUL <= 45 cycles. Slot window = last cycle + predicted RUL +/- 10 cycles.
- Result: RMSE 17.90 cycles, MAE 14.24, NASA asymmetric score 295.88, max abs error 47.68. 25 of 100 units flagged for a slot within 45 cycles: 25 hits, 0 false flags, 3 missed; 28 units truly in the 45-cycle window. Example flagged unit 20: last cycle 184, predicted RUL 14.1, true 16, slot window [188, 208]. Second metric: NASA asymmetric score. Drift check: 21 sensors, top drift sensor 4 at +0.46% (first vs last 30 test cycles). Adversarial: freezing sensor 9 at first-cycle value for all test units lifts RMSE from 17.90 to 18.18 (+0.27), passed=true.
- Tests: 6. Thinking skills (5): decomposition, pattern recognition, expected value, iterative refinement, scenario planning.
- Insight: raw sensor levels plus early and recent deltas cut RMSE from 21.89 (raw only) to 17.90 and give a 25-unit slot list with zero false flags at the 45-cycle window. Decision: GO EUR 6,200 per fleet. Risk killed: a fixed-interval maintenance calendar and a constant-RUL forecast (best constant 80 cycles: RMSE 41.80).

## BLOCKED-TOOL
- Hosted URL, live Grafana, Docker daemon and Neon DB are BLOCKED-TOOL for this track and already logged. No hosted link is claimed.
- `data.matr.io` canonical batch CSV returned an HTML landing page; the fetch uses the processed mirror of the same Severson et al. dataset (exact error in provenance and agent logs).
- Raw data files are not committed; `day11/fetch_d11.py` pulls them.

## Test count
18/18 tests pass from a fresh clone after `python3 day11/fetch_d11.py` (P34 6, P35 6, P36 6).
