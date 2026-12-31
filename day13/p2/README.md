# P2 - Bahrain Airspace Anomaly Watch - PROTOTYPE

PROTOTYPE piece. Local multi-agent prototype only. No hosted URL exists (BLOCKED-TOOL).

- Track 8, Day 13 (2026-12-31), owner Ashwin Sriramoju, repo `ashwinsriramoju296/t8-frontier-multiagent`.
- Industry: Surveillance / Flight Tracking. Country: Bahrain.
- Skill applied: ponytail (smallest complete change, plain explanation).

## Problem
Watch airspace and flight movement anomalies over Bahrain. Combine live visibility and wind gust forecast with live aircraft state vectors in the Bahrain bounding box (25.5-26.6N, 50.0-51.2E). Flag low-visibility hours and risk band for an operator.

## Datasets (real, public, live fetch)
- Open-Meteo Forecast API (Manama): https://api.open-meteo.com/v1/forecast?latitude=26.23&longitude=50.58&current=temperature_2m,relative_humidity_2m,wind_speed_10m,wind_gusts_10m,visibility,weather_code,precipitation&hourly=visibility,wind_gusts_10m&forecast_days=1&timezone=UTC
- OpenSky Network REST API (states/all in bbox): https://opensky-network.org/api/states/all?lamin=25.5&lomin=50.0&lamax=26.6&lomax=51.2
- Day 10 used Open-Meteo archive Manama; this piece uses the live forecast API and OpenSky, so no dataset reuse.

## Agents and logs
7 agents run in order: Research, Data, Model, Build, Observe, Creative, Chief. Each agent writes its own step to `agent_log_p2.json` with role, input, action, output, status. Live run 2026-12-31: 2 aircraft seen (GFA525, EQE202), min hourly visibility 3,320 m, max hourly gust 34.2 km/h, risk score 69.6, band HIGH.

## Build and tests
- Run: `python3 day13/p2/runner.py` (stdlib only, one retry per fetch).
- Tests: `python3 -m unittest discover -s day13/p2 -p "test_p2.py"` -> 7 tests, all pass.
- Proof files: Dockerfile, grafana.json, schema.json, BLOCKED-TOOL.md.

## Thinking skills
- Anomaly detection
- Bayesian updating
- Track correlation
- False-positive control
- Scenario simulation
- Coverage gap analysis
- Escalation economics

## Insight / decision / risk
- Insight: low visibility hours (3 under 5,000 m) plus a 34.2 km/h gust peak drive the HIGH band even with only 2 aircraft tracked.
- Decision: keep watch at HIGH and verify the low-visibility window before rerouting checks.
- Risk: a single-source weather feed could over-fire. Guard: confirm with a second feed before any alert.

## Pricing and channel
- BHD 3,200 setup + BHD 380/month.
- Channel: LinkedIn + Slack.
