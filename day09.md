# Track 8 - Day 9 - 2026-12-27 - Frontier Multi-Agent Engineering

Three prototypes, 7 agents each (Research, Data, Model, Build, Observe, Creative, Chief).
Python standard library only. Every piece writes `agent_log_p<N>.json` with role,
input, action, output and status. The Chief step reads the other six logs and
writes a decision. Tests use `unittest`.

## Run from a fresh clone

```bash
python3 fetch_d09.py
python3 -m unittest discover -s tests_d09 -t . -v     # 26 tests
python3 d09_run_all.py                                 # 3 pipelines + tests
```

`fetch_d09.py` pulls the three public datasets and writes `data/d09/provenance.json`
with the exact URL, licence, row count and UTC pull time. Data is fetched, not
committed (root `.gitignore` ignores `data/`, and the AI4I file is 522 KB).

## Pieces

| # | Prototype | Industry | Country | Buyer archetype | Price |
|---|---|---|---|---|---|
| 1 | STORAGEWATCH-KW | Oil / Energy Storage | Kuwait | terminal tank-farm reliability engineer | KWD 2,400/month per tank farm |
| 2 | YARDLOGIC-BH | Yacht / Car-Yacht Dealing or Manufacturing | Bahrain | yard service manager | BHD 780/month per yard |
| 3 | CLINTRIAGE-MC | Hospital / Healthcare | Monaco | clinic triage desk lead | EUR 2,100/month per clinic desk |

### P1 STORAGEWATCH-KW - `d09_p1_kuwait_storagewatch/`
- Dataset: NASA POWER API daily point data, Ahmadi 29.0769N 48.0838E, 2026-11-01..2026-12-26.
  Licence: NASA open data, public domain.
  URL: `https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,RH2M,WS2M,PRECTOTCORR,ALLSKY_SFC_SW_DWN&community=RE&longitude=48.0838&latitude=29.0769&start=20261101&end=20261226&format=JSON`
- Rows got: 56. Pulled: 2026-12-27T08:35:06Z.
- Code: 5 stated threshold rules (RH>=65%, rain>=5mm, wind>=6.5 m/s, sun>=3.5 kWh/m2, T>=30C), weights sum 11, score 0-100, WATCH>=25, ALERT>=60; missing-row fallback.
- Result: period peak 55/100 on 2026-12-01 (SHELL_CORROSION + BUND_FLOOD). Today WATCH on 12 valid of 14 days; 13 of 280 cells were NASA fill (-999), 2026-12-25 and 2026-12-26 are NODATA. Fallback returns INSUFFICIENT_FEED when fewer than 5 valid days remain.
- Tests: 9. Thinking skills (8): first principles, systems thinking, inversion, bottleneck analysis, feedback loops, trade-off analysis, pre-mortem, scenario planning.
- Key insight: the last 2 days of the feed are fill values; without a missing-row state the board would show a false CLEAR. Decision: GO. Risk killed: treating a missing row as a safe day.

### P2 YARDLOGIC-BH - `d09_p2_bahrain_yardlogic/`
- Dataset: AI4I 2020 Predictive Maintenance Dataset, UCI ID 601. Licence: CC BY 4.0.
  URL: `https://archive.ics.uci.edu/static/public/601/ai4i+2020+predictive+maintenance+dataset.zip`
- Rows got: 10000, 339 failures (3.39%). Pulled: 2026-12-27T08:35:07Z.
- EngineAD note: the EngineAD DOI `10.5683/SP3/TX13P1` files are 115-488 MB pickles each, too big for this run window. AI4I 2020 was used instead.
- Code: 4 stated physics rules (HDF delta<8.6K, PWF power outside 3.5-9 kW, OSF wear x torque above type limit, TWF wear>=200 min), score 0-100, bands P1-P4, served by a stdlib `http.server` handler (`/health`, `/worklist?limit=&priority=`, `/asset/<udi>`).
- Result: P1 has 487 assets with a 19.51% failure rate, 5.75x the 3.39% base; P2 10.68%, P3 11.55%, P4 1.58%. Top asset UDI 503 (L47682), score 100, TWF.
- Tests: 9, including an HTTP round trip. Thinking skills (8): analogical thinking, pattern recognition, decomposition, abstraction, constraint removal, iterative refinement, expected value, red teaming.
- Key insight: no labels are needed to rank work; four physics rules beat the flat list by 5.75x. Decision: GO. Risk killed: training a model and a single failure flag.

### P3 CLINTRIAGE-MC - `d09_p3_monaco_clintriage/`
- Dataset: UCI Heart Disease, Cleveland processed, ID 45. Licence: CC BY 4.0.
  URL: `https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data`
- Rows got: 303, 6 dropped for `?`, 297 used, 139 positive in the raw file (137 after the drop). Pulled: 2026-12-27T08:35:07Z.
- Code: logistic regression by gradient descent (600 epochs, lr 0.25), train 198 / test 99 (every 3rd row). Baseline on the same 99 rows: `oldpeak >= 1.0`.
- Result (same rows): model accuracy 0.8384 against baseline 0.7273; AUROC 0.9066 against 0.7874; sensitivity 0.80 against 0.6667; specificity 0.8704 against 0.7778. Baseline misses 15 of 45 test positives, model misses 9.
- Tests: 8. Thinking skills (8): second-order thinking, base rates, decision theory, calibration, information asymmetry, falsification, constraint removal, red teaming.
- Key insight: the model earns its place only by beating a stated single-marker rule on identical patients. Decision: GO. Risk killed: the single-marker screen. Limit: ca and thal are downstream tests, so this is referral triage, not a first-visit screen.

## BLOCKED-TOOL
- BLOCKED-TOOL: no hosted URL and no Docker daemon in this VM, so no live deployment link is given. Nothing was invented.
- BLOCKED-TOOL: EngineAD files are 115-488 MB each; not downloaded in the run window. AI4I 2020 used for P2.
- BLOCKED-TOOL: the AI4I CSV (522 KB) and Cleveland file (18 KB) are not committed inline; `fetch_d09.py` pulls them in one command.

## Test count
26/26 tests pass from a fresh clone after `python3 fetch_d09.py` (P1 9, P2 9, P3 8).
