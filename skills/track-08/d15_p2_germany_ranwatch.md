# Skill - D15 P2 Germany 5G / Open RAN Readiness Watch

- Track 8, Day 15 (2027-01-02). Industry: 40. 5G / Open RAN. Country: Germany.
- Saved account skill applied: ponytail (smallest complete change, plain explanation).

## What the skill does
Read two World Bank indicators for Germany (mobile subscriptions per 100 and
internet users %), score 5G / Open RAN readiness, and return a band with a
Chief decision, a risk statement and an Observe production check.

## Method
1. Research: pick public indicators and record URLs.
2. Data: fetch live, one retry, take the latest non-null year.
3. Model: readiness = 60% mobile density above 100 per 100 + 40% internet above 80%, capped 0-100.
   Band: LOW < 40, WATCH < 70, HIGH >= 70.
4. Build: stdlib-only runner, 7 agents, each writes its own step.
5. Observe: alert if mobile < 120 per 100, internet < 90%, or fetch fails.
6. Creative: name the offer. Buyer: network planning lead. Channel: LinkedIn + Slack.
7. Chief: decision and risk.

## Thinking skills (7)
Systems thinking; First-principles reasoning; Base-rate anchoring; Threshold triage; Constraint mapping; Uncertainty quantification; Failure-mode analysis.

## Reuse check
Dataset URLs: https://api.worldbank.org/v2/country/DEU/indicator/IT.CEL.SETS.P2?format=json&per_page=5&date=2021:2025 and https://api.worldbank.org/v2/country/DEU/indicator/IT.NET.USER.ZS?format=json&per_page=5&date=2021:2025
