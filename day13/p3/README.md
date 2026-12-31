# P3 - Monaco Race Event Risk Watch - PROTOTYPE

PROTOTYPE piece. Local multi-agent prototype only. No hosted URL exists (BLOCKED-TOOL).

- Track 8, Day 13 (2026-12-31), owner Ashwin Sriramoju, repo `ashwinsriramoju296/t8-frontier-multiagent`.
- Industry: Race Tracks / F1. Country: Monaco.
- Skill applied: ponytail (smallest complete change, plain explanation).

## Problem
Watch race event crowd, weather and track risk for Monaco. Combine live hourly wind gust and rain probability forecast, live air quality, and NASA POWER daily history to flag the risk band and the gust window for race control.

## Datasets (real, public, live fetch)
- Open-Meteo Forecast API (Monaco): https://api.open-meteo.com/v1/forecast?latitude=43.7384&longitude=7.4246&current=temperature_2m,precipitation,wind_gusts_10m,weather_code&hourly=precipitation_probability,wind_gusts_10m&forecast_days=1&timezone=UTC
- Open-Meteo Air Quality API (Monaco): https://air-quality-api.open-meteo.com/v1/air-quality?latitude=43.7384&longitude=7.4246&current=pm10,pm2_5
- NASA POWER Daily API (Monaco, T2M, PRECTOTCORR, WS2M, ALLSKY_SFC_SW_DWN): https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,PRECTOTCORR,WS2M,ALLSKY_SFC_SW_DWN&community=RE&longitude=7.4246&latitude=43.7384&start=20261218&end=20261230&format=JSON
- None of these datasets was used on days 10-12.

## Agents and logs
7 agents run in order: Research, Data, Model, Build, Observe, Creative, Chief. Each agent writes its own step to `agent_log_p3.json` with role, input, action, output, status. Live run 2026-12-31 08:30 UTC: peak gust 49.7 km/h at 2026-12-31T15:00 UTC, max rain probability 100%, NASA POWER 11 valid days, rain total 40.68 mm (fill values dropped), PM10 5.5, risk score 84.2, band HIGH.

## Build and tests
- Run: `python3 day13/p3/runner.py` (stdlib only, one retry per fetch).
- Tests: `python3 -m unittest discover -s day13/p3 -p "test_p3.py"` -> 7 tests, all pass.
- Proof files: Dockerfile, grafana.json, schema.json, BLOCKED-TOOL.md.

## Thinking skills
- Scenario simulation
- Risk decomposition
- Weather-window modeling
- Crowd-density reasoning
- Decision theory
- Constraint mapping
- Trade-off analysis

## Insight / decision / risk
- Insight: a 49.7 km/h gust peak at 15:00 UTC and 100% early rain probability drive the HIGH band; air quality is clean (PM10 5.5).
- Decision: race watch HIGH, flag the 15:00 UTC gust window for grandstand and trackside checks.
- Risk: a single forecast hour could be an outlier. Guard: require two consecutive model hours before a flags call.

## Pricing and channel
- EUR 6,500 setup + EUR 750/month.
- Channel: LinkedIn + Slack.
