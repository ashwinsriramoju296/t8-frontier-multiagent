# P2 - Germany 5G / Open RAN Readiness Watch - PROTOTYPE

PROTOTYPE piece. Local multi-agent prototype only. No hosted URL exists (BLOCKED-TOOL).

- Track 8, Day 15 (2027-01-02), owner Ashwin Sriramoju, repo `ashwinsriramoju296/t8-frontier-multiagent`.
- Industry: 40. 5G / Open RAN. Domain: Telecom, Chip, Hardware. Country: Germany.
- Saved account skill applied: ponytail (smallest complete change, plain explanation).

## Problem
Score 5G and Open RAN readiness for Germany. Combine mobile cellular
subscription density with internet use, score readiness, and give a network
planner a pilot band.

## Dataset (real, public, live fetch)
- World Bank IT.CEL.SETS.P2, mobile cellular subscriptions per 100 people, Germany:
  https://api.worldbank.org/v2/country/DEU/indicator/IT.CEL.SETS.P2?format=json&per_page=5&date=2021:2025
- World Bank IT.NET.USER.ZS, individuals using the Internet (% of population), Germany:
  https://api.worldbank.org/v2/country/DEU/indicator/IT.NET.USER.ZS?format=json&per_page=5&date=2021:2025
- Read on 2027-01-02 (API updated 2026-12-16): mobile 2025 = 126.55 per 100; internet 2025 = 94.58%.
- Not used on days 12-14.

## Agents and logs
7 agents run in order: Research, Data, Model, Build, Observe, Creative, Chief.
Each writes its own step to `agent_log_p2.json` with role, input, action, output, status.
Live run: readiness score 61.0, band WATCH.

## Build and tests
- Run: `python3 day15/p2_germany_ranwatch/runner.py` (stdlib only, one retry per fetch).
- Tests: `python3 -m unittest discover -s day15/p2_germany_ranwatch -p "test_p2.py"` -> 8 tests, all pass.
- Proof files: Dockerfile, grafana.json, schema.json.

## Thinking skills (7)
- Systems thinking
- First-principles reasoning
- Base-rate anchoring
- Threshold triage
- Constraint mapping
- Uncertainty quantification
- Failure-mode analysis

## Insight / decision / risk
- Insight: mobile density is 126.55 per 100 and 94.58% use the internet, so readiness is mid-band, not top-band.
- Decision (Chief): PREPARE-RFQ, band WATCH, score 61.0. Run an Open RAN pilot on 5 sites.
- Risk (Chief): the World Bank annual series lags one year. Guard: compare with national regulator data each quarter.
- Observe check: alert if mobile falls under 120 per 100, internet falls under 90%, or the fetch fails.

## Pricing (EUR)
- Price: EUR 4,200 setup + EUR 520 per month.
- Buyer: network planning lead at a German mobile operator or tower company.
- Channel: LinkedIn + Slack.
- Includes: readiness score, band, source URLs, quarterly re-score, one alert feed.
