# Skill - D15 P3 Italy Freshwater Stress Watch

- Track 8, Day 15 (2027-01-02). Industry: 59. Hydrology. Country: Italy.
- Saved account skill applied: ponytail (smallest complete change, plain explanation).

## What the skill does
Read World Bank ER.H2O.INTR.PC for Italy, score freshwater stress from
renewable internal freshwater per capita, and return a band with a Chief
decision, a risk statement and an Observe production check.

## Method
1. Research: pick the public indicator and record its URL.
2. Data: fetch live, one retry, keep non-null years only.
3. Model: stress = (4000 - m3 per capita) / 2500, capped 0-100.
   Band: LOW < 40, WATCH < 70, HIGH >= 70.
4. Build: stdlib-only runner, 7 agents, each writes its own step.
5. Observe: alert if the latest valid year is older than 3 years, water < 3000 m3, or fetch fails.
6. Creative: name the offer. Buyer: basin authority or water utility planner. Channel: LinkedIn + Slack.
7. Chief: decision and risk.

## Thinking skills (7)
Systems thinking; First-principles reasoning; Base-rate anchoring; Threshold triage; Trend momentum reasoning; Uncertainty quantification; Failure-mode analysis.

## Reuse check
Dataset URL: https://api.worldbank.org/v2/country/ITA/indicator/ER.H2O.INTR.PC?format=json&per_page=20&date=2010:2025
