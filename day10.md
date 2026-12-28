# Track 8 - Day 10 - 2026-12-28 - Frontier Multi-Agent Engineering

Three prototypes, 7 agents each (Research, Data, Model, Build, Observe, Creative, Chief).
Python standard library only. Each piece writes `agent_log_p<N>.json` with role,
input, action, output, status. Chief reads the six logs and writes decision, risk
killed, next action, buyer and price line.

## Run from a fresh clone

```bash
python3 day10/fetch_d10.py
python3 -m unittest discover -s day10/tests -t . -v     # 18 tests
python3 day10/run_all.py                               # 3 pipelines + tests
```

`fetch_d10.py` pulls the datasets and writes `data/d10/provenance.json`.

## Pieces

| # | Prototype | Industry | Country | Price |
|---|---|---|---|---|
| 1 | GRIDWATCH-KW | Oil / Energy Storage | Kuwait | KWD 1,900/month per planning desk |
| 2 | HEATDECK-BH | Aviation | Bahrain | BHD 650/month per ground-ops station |
| 3 | RENSHARE-EU | Oil and Petrochemical | EU | EUR 2,400/month per analyst seat |

### P1 GRIDWATCH-KW - `day10/p1_kuwait_gridwatch/`
- Dataset: World Bank EG.USE.ELEC.KH.PC, Kuwait, CC BY 4.0, 35 rows (1990-2024), pull 2026-12-28T08:41:42Z.
- Result: 16626.02 kWh/capita in 2024, 5y CAGR +1.556% FLAT; holdout 2024 linear 8.60% vs naive 0.78%; Chief uses naive 16626.02.
- Tests: 6. Skills: first principles, systems thinking, inversion, bottleneck analysis, feedback loops, trade-off analysis, pre-mortem, scenario planning.
- Insight: linear trend loses to flat baseline. Decision: GO KWD 1,900/month. Risk killed: linear-trend forecast.

### P2 HEATDECK-BH - `day10/p2_bahrain_heatdeck/`
- Dataset: Open-Meteo archive, Manama Bahrain, 2026-11-01..2026-12-20, CC BY 4.0, 50 rows, pull 2026-12-28T08:41:42Z.
- Rules: HEAT Tmax>=35C (3), WIND>=25 km/h (2), RAIN>=5mm (2); score 0-7; WATCH 2+, ALERT 5+.
- Result: 18 of 50 hazard days (HEAT 7, WIND 10, RAIN 2); peak 4/7 WATCH 2026-11-11; last day WATCH.
- Tests: 6. Skills: analogical thinking, pattern recognition, decomposition, abstraction, constraint removal, iterative refinement, expected value, red teaming.
- Insight: 12 of 18 hazard days are wind or rain. Decision: GO BHD 650/month. Risk killed: heat-only alert.

### P3 RENSHARE-EU - `day10/p3_eu_renshare/`
- Dataset: Eurostat nrg_ind_ren, EU27_2020, 2004-2025, 6 balances, CC BY 4.0, 96 rows, pull 2026-12-28T08:41:43Z.
- Result: overall 26.596% in 2025, 15.904 pp under 42.5%; needs +9.828%/yr vs +4.969%/yr actual; linear 2030 29.33%; holdout 0.861 pp; electricity 49.933%, heating 28.013%, transport 10.399%.
- Tests: 6. Skills: second-order thinking, base rates, decision theory, calibration, information asymmetry, falsification, constraint removal, red teaming.
- Insight: electricity-only headline hides the gap. Decision: GO EUR 2,400/month. Risk killed: single-sector headline.

BLOCKED-TOOL: no hosted URL, Docker daemon, live Grafana or Neon DB in this VM.
Test count: 18/18 pass after `python3 day10/fetch_d10.py` (P1 6, P2 6, P3 6).
