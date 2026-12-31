# P1 - Kuwait Desalination Membrane Health Triage - PROTOTYPE

PROTOTYPE piece. Local multi-agent prototype only. No hosted URL exists (BLOCKED-TOOL).

- Track 8, Day 13 (2026-12-31), owner Ashwin Sriramoju, repo `ashwinsriramoju296/t8-frontier-multiagent`.
- Industry: Water / Desalination. Country: Kuwait.
- Skill applied: ponytail (smallest complete change, plain explanation).

## Problem
Triage intake and membrane health for a Kuwait desalination plant. Combine NASA POWER daily heat, humidity, rain and solar readings with World Bank freshwater withdrawal context to score fouling risk and issue an operator triage band.

## Datasets (real, public, live fetch)
- NASA POWER Daily API (Kuwait City 26.22N, 50.58E; T2M, RH2M, PRECTOTCORR, ALLSKY_SFC_SW_DWN): https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,RH2M,PRECTOTCORR,ALLSKY_SFC_SW_DWN&community=RE&longitude=50.58&latitude=26.22&start=20261218&end=20261230&format=JSON
- World Bank Open Data indicator ER.H2O.FWTL.K3 (freshwater withdrawals, billion cubic metres): https://api.worldbank.org/v2/country/KWT/indicator/ER.H2O.FWTL.K3?format=json&per_page=10&date=2015:2024
- None of these datasets was used on days 10-12.

## Agents and logs
7 agents run in order: Research, Data, Model, Build, Observe, Creative, Chief. Each agent writes its own step to `agent_log_p1.json` with role, input, action, output, status. Live run: 11 valid days (2 fill days dropped), mean temp 18.052 C, mean RH 63.922%, rain total 0.17 mm, mean solar 3.306 kWh/m2, World Bank 0.7701 bn m3 (2022), risk score 50.4, band WATCH.

## Build and tests
- Run: `python3 day13/p1/runner.py` (stdlib only, one retry per fetch).
- Tests: `python3 -m unittest discover -s day13/p1 -p "test_p1.py"` -> 7 tests, all pass.
- Proof files: Dockerfile, grafana.json, schema.json, BLOCKED-TOOL.md.

## Thinking skills
- Systems thinking
- First-principles reasoning
- Base-rate anchoring
- Threshold triage
- Feedback loops
- Uncertainty quantification
- Failure-mode analysis

## Insight / decision / risk
- Insight: high humidity (63.9%) and steady solar load with almost no rain (0.17 mm) put membrane fouling at WATCH, not HIGH.
- Decision: keep normal monitoring and schedule one intake screen check.
- Risk: 2 of 13 NASA POWER days were fill values (-999). Guard: drop fill values and require 5+ valid days before scoring.

## Pricing and channel
- KWD 3,800 setup + KWD 420/month.
- Channel: LinkedIn + Slack.
