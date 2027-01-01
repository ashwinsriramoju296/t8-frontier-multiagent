# P1 - France Hotel Demand Watch - PROTOTYPE

PROTOTYPE piece. Local multi-agent prototype only. No hosted URL exists (BLOCKED-TOOL).

- Track 8, Day 15 (2027-01-02), owner Ashwin Sriramoju, repo `ashwinsriramoju296/t8-frontier-multiagent`.
- Industry: 13. Hotel. Domain: Marine, Luxury, Travel. Country: France.
- Saved account skill applied: ponytail (smallest complete change, plain explanation).

## Problem
Track annual hotel demand in France. Read nights spent at hotels, holiday
accommodation and campsites, score demand momentum, and give a hotel operator a
staffing and capacity band.

## Dataset (real, public, live fetch)
- Eurostat `tour_occ_ninat`, nights spent at tourist accommodation establishments, France, total residents, NACE I551-I553, annual:
  https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tour_occ_ninat?format=JSON&lang=EN&geo=FR&unit=NR&nace_r2=I551-I553&c_resid=TOTAL&sinceTimePeriod=2020
- Read on 2027-01-02 (dataset updated 2026-10-12): 2025 = 471,652,349 nights; 2024 = 457,644,262 nights. Year on year: +3.06%.
- Not used on days 12-14.

## Agents and logs
7 agents run in order: Research, Data, Model, Build, Observe, Creative, Chief.
Each writes its own step to `agent_log_p1.json` with role, input, action, output, status.
Live run: demand score 80.6, band HIGH.

## Build and tests
- Run: `python3 day15/p1_france_hotelwatch/runner.py` (stdlib only, one retry per fetch).
- Tests: `python3 -m unittest discover -s day15/p1_france_hotelwatch -p "test_p1.py"` -> 8 tests, all pass.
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
- Insight: nights rose 3.06% year on year to 471.7 million in 2025, so demand momentum is strong.
- Decision (Chief): RAISE-STAFFING, band HIGH, score 80.6. Add housekeeping shifts for next summer.
- Risk (Chief): Eurostat annual revisions can move the 2025 figure. Guard: re-score every release and flag a revision over 2%.
- Observe check: alert if the Eurostat fetch fails or nights drop over 5% year on year for 2 runs.

## Pricing (EUR)
- Price: EUR 3,900 setup + EUR 450 per month.
- Buyer: revenue manager at a French hotel group (5-40 properties).
- Channel: LinkedIn + Slack.
- Includes: annual demand score, band, source URL, 12 monthly re-scores, one alert feed.
