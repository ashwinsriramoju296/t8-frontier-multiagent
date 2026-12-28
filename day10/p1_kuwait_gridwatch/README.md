# P1 GRIDWATCH-KW - Kuwait per-capita power trend watch

- Archetype client: Kuwait utility or ministry demand planner (no name given)
- Industry: Oil / Energy Storage
- Country: Kuwait
- Buyer archetype: Kuwait utility / ministry demand planner
- Problem: an annual per-capita power series can mislead if a straight trend line is used without a holdout check. The desk needs the trend state, a backtest and one stated forecast.
- Code: `grid.py` (CAGR, linear fit, backtest, state), `p1_steps.py` (six agent steps), `pipeline.py` (7 agents, Chief, log), fetch is `../fetch_d10.py`
- Dataset: World Bank indicator EG.USE.ELEC.KH.PC, electric power consumption per capita (kWh), Kuwait. Licence: World Bank Open Data, CC BY 4.0. URL: `https://api.worldbank.org/v2/country/KWT/indicator/EG.USE.ELEC.KH.PC?format=json&per_page=100`. Rows got: 35, 1990-2024. Pull: 2026-12-28T08:41:42Z.
- Result: latest 16626.02 kWh/capita in 2024; 5-year CAGR +1.556%, state FLAT; 1-year holdout linear error 8.60% vs naive last-value 0.78%; Chief uses the naive forecast 16626.02 for 2025 and kills the linear extrapolation.
- Tests passed: 6 of 6 in `day10/tests/test_p1.py`
- Thinking skills (8): first principles, systems thinking, inversion, bottleneck analysis, feedback loops, trade-off analysis, pre-mortem, scenario planning
- Key insight: the linear trend loses to the flat last-value baseline on the 2024 holdout (8.60% vs 0.78%). A forecast chart alone would have hidden that.
- Decision made: GO at KWD 1,900/month per utility planning desk. State FLAT.
- Risk killed: the linear-trend forecast and a single-point extrapolation.
- MCPs used: GitHub, Google Sheets, Notion, Linear, Jira, Slack.
- Price line: KWD 1,900/month per utility planning desk.

Run: `python3 day10/fetch_d10.py && python3 day10/p1_kuwait_gridwatch/pipeline.py`
