# P3 - Italy Freshwater Stress Watch - PROTOTYPE

PROTOTYPE piece. Local multi-agent prototype only. No hosted URL exists (BLOCKED-TOOL).

- Track 8, Day 15 (2027-01-02), owner Ashwin Sriramoju, repo `ashwinsriramoju296/t8-frontier-multiagent`.
- Industry: 59. Hydrology. Domain: Bio, Medical, Water. Country: Italy.
- Saved account skill applied: ponytail (smallest complete change, plain explanation).

## Problem
Score freshwater stress for Italy. Read renewable internal freshwater per
capita, score stress, and give a basin authority a monitoring band.

## Dataset (real, public, live fetch)
- World Bank ER.H2O.INTR.PC, renewable internal freshwater resources per capita, Italy:
  https://api.worldbank.org/v2/country/ITA/indicator/ER.H2O.INTR.PC?format=json&per_page=20&date=2010:2025
- Read on 2027-01-02 (API updated 2026-12-16): 2022 = 3,092.50 m3 per capita; 2021 = 3,086.25 m3 per capita. 2023 and 2024 are null.
- Not used on days 12-14.

## Agents and logs
7 agents run in order: Research, Data, Model, Build, Observe, Creative, Chief.
Each writes its own step to `agent_log_p3.json` with role, input, action, output, status.
Live run: stress score 36.3, band LOW.

## Build and tests
- Run: `python3 day15/p3_italy_hydrowatch/runner.py` (stdlib only, one retry per fetch).
- Tests: `python3 -m unittest discover -s day15/p3_italy_hydrowatch -p "test_p3.py"` -> 8 tests, all pass.
- Proof files: Dockerfile, grafana.json, schema.json.

## Thinking skills (7)
- Systems thinking
- First-principles reasoning
- Base-rate anchoring
- Threshold triage
- Trend momentum reasoning
- Uncertainty quantification
- Failure-mode analysis

## Insight / decision / risk
- Insight: 3,092.5 m3 per capita sits above the stress line, so the band is LOW, but the newest value is 2022.
- Decision (Chief): KEEP-MONITORING, band LOW, score 36.3. Refresh the basin buffer plan each year.
- Risk (Chief): the series has no 2023 or 2024 value. Guard: flag any missing year and score on the latest valid year.
- Observe check: alert if the latest valid year is older than 3 years, water falls under 3,000 m3, or the fetch fails.

## Pricing (EUR)
- Price: EUR 3,600 setup + EUR 400 per month.
- Buyer: water planning lead at an Italian basin authority or water utility.
- Channel: LinkedIn + Slack.
- Includes: stress score, band, source URL, yearly re-score, one alert feed.
