# Track 08 - Day 10 (2026-12-28) - Frontier Multi-Agent Engineering

Day 10 skill file. Code lives in `day10/`, tests in `day10/tests/`.

## Fixed 7-agent shape (every prototype)
Research, Data, Model, Build, Observe, Creative, Chief. Each role writes one
step to `agent_log_p<N>.json` with `role`, `input`, `action`, `output`, `status`.
The Chief step reads the six earlier logs and writes a decision, the risk it
killed, a next action, the buyer and a price line.

## Day 10 rules learned
1. Fetch the dataset and write provenance (name, licence, URL, row count, UTC
   pull time) before any model code. `day10/fetch_d10.py` does this once.
2. Backtest a forecast against the naive last-value baseline on the same row.
   If the trend loses, use the naive value and say so in the Chief log.
3. State thresholds from a public rule or standard, never tune them on the
   result. Count each hazard day separately so one headline cannot hide others.
4. Decode the full JSON-stat cube, not one slice. Report the sector spread
   beside the overall target and show the required pace against the actual pace.
5. Every piece has a short-feed fallback that returns a status, never a quiet pass.

## Day 10 pieces
- P1 GRIDWATCH-KW - Oil / Energy Storage, Kuwait, KWD 1,900/month per planning desk - World Bank EG.USE.ELEC.KH.PC (CC BY 4.0), 35 rows 1990-2024. 16626.02 kWh/capita in 2024, 5y CAGR +1.556% FLAT; holdout linear 8.60% vs naive 0.78%. Tests 6/6. Skills: first principles, systems thinking, inversion, bottleneck analysis, feedback loops, trade-off analysis, pre-mortem, scenario planning.
- P2 HEATDECK-BH - Aviation, Bahrain, BHD 650/month per ground-ops station - Open-Meteo archive Manama (CC BY 4.0), 50 days 2026-11-01..2026-12-20. 18 hazard days (HEAT 7, WIND 10, RAIN 2); peak 4/7 WATCH 2026-11-11. Tests 6/6. Skills: analogical thinking, pattern recognition, decomposition, abstraction, constraint removal, iterative refinement, expected value, red teaming.
- P3 RENSHARE-EU - Oil and Petrochemical, EU, EUR 2,400/month per analyst seat - Eurostat nrg_ind_ren (CC BY 4.0), 96 rows, 6 balances. Overall 26.596% in 2025, gap 15.904 pp; needs +9.828%/yr vs +4.969%/yr actual; transport 10.399%. Tests 6/6. Skills: second-order thinking, base rates, decision theory, calibration, information asymmetry, falsification, constraint removal, red teaming.

## Links
- Day summary: [day10.md](../../day10.md)
- P1: [pipeline.py](../../day10/p1_kuwait_gridwatch/pipeline.py)
- P2: [pipeline.py](../../day10/p2_bahrain_heatdeck/pipeline.py)
- P3: [pipeline.py](../../day10/p3_eu_renshare/pipeline.py)
