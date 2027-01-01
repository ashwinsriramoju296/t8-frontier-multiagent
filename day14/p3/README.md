# P3 - Monaco Digital Services and Air Quality - PROTOTYPE

PROTOTYPE piece. Local multi-agent prototype only. No hosted URL exists (BLOCKED-TOOL).

- Track 8, Day 14 (2027-01-01), owner Ashwin Sriramoju, repo `ashwinsriramoju296/t8-frontier-multiagent`.
- Industry: 47. Computer Vision. Country: Monaco.
- Skill applied: ponytail (smallest complete change, plain explanation).

## Problem
Triage digital service risk for a Monaco site. Combine Open-Meteo air quality readings with World Bank internet user share to score service risk and issue an operator triage band.

## Datasets (real, public, live fetch)
- Open-Meteo Air Quality API (Monaco 43.73N, 7.42E; PM10, PM2.5, ozone, NO2): https://air-quality-api.open-meteo.com/v1/air-quality?latitude=43.7384&longitude=7.4246&current=pm10,pm2_5,ozone,nitrogen_dioxide&timezone=auto
- World Bank Open Data indicator IT.NET.USER.ZS (individuals using the internet): https://api.worldbank.org/v2/country/MCO/indicator/IT.NET.USER.ZS?format=json&per_page=10&date=2010:2023
- None of these datasets was used on days 10-12.

## Agents and logs
7 agents run in order: Research, Data, Model, Build, Observe, Creative, Chief. Each agent writes its own step to `agent_log_p3.json` with role, input, action, output, status. Live run: digital risk 17.2, band LOW.

## Build and tests
- Run: `python3 day14/p3/runner.py` (stdlib only, one retry per fetch).
- Tests: `python3 -m unittest discover -s day14/p3 -p "test_p3.py"` -> 7 tests, all pass.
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
- Insight: clean air and near-universal internet keep digital service risk LOW.
- Decision: keep normal monitoring and schedule one review cycle.
- Risk: stale air quality data could hide a spike. Guard: require a fresh reading inside 24 hours before scoring.

## Pricing and channel
- EUR 4,500 setup + EUR 480/month.
- Channel: LinkedIn + Slack.
