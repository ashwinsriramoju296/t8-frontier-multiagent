# P2 - Bahrain Telecom and Chip Link Risk - PROTOTYPE

PROTOTYPE piece. Local multi-agent prototype only. No hosted URL exists (BLOCKED-TOOL).

- Track 8, Day 14 (2027-01-01), owner Ashwin Sriramoju, repo `ashwinsriramoju296/t8-frontier-multiagent`.
- Industry: 43. System on Chip (SoC). Country: Bahrain.
- Skill applied: ponytail (smallest complete change, plain explanation).

## Problem
Triage telecom and chip link risk for a Bahrain site. Combine Open-Meteo live weather with the NOAA SWPC planetary K-index to score link risk and issue an operator triage band.

## Datasets (real, public, live fetch)
- Open-Meteo Forecast API (Manama 26.22N, 50.58E; temperature, humidity, wind): https://api.open-meteo.com/v1/forecast?latitude=26.2285&longitude=50.5860&current=temperature_2m,relative_humidity_2m,wind_speed_10m&timezone=auto
- NOAA SWPC Planetary K-index (JSON): https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json
- None of these datasets was used on days 10-12.

## Agents and logs
7 agents run in order: Research, Data, Model, Build, Observe, Creative, Chief. Each agent writes its own step to `agent_log_p2.json` with role, input, action, output, status. Live run: link risk 48.1, band WATCH.

## Build and tests
- Run: `python3 day14/p2/runner.py` (stdlib only, one retry per fetch).
- Tests: `python3 -m unittest discover -s day14/p2 -p "test_p2.py"` -> 7 tests, all pass.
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
- Insight: moderate K-index with elevated humidity pushes link risk to WATCH.
- Decision: keep watch and verify the low-visibility window before reroute.
- Risk: single weather feed could over-fire. Guard: confirm with a second feed before alerting.

## Pricing and channel
- BHD 3,200 setup + BHD 380/month.
- Channel: LinkedIn + Slack.
