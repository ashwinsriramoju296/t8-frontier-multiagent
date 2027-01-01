# Skill - D15 P1 France Hotel Demand Watch

- Track 8, Day 15 (2027-01-02). Industry: 13. Hotel. Country: France.
- Saved account skill applied: ponytail (smallest complete change, plain explanation).

## What the skill does
Read Eurostat tour_occ_ninat for France, score annual hotel demand momentum,
and return a band with a Chief decision, a risk statement and an Observe production check.

## Method
1. Research: pick one public dataset and record its URL.
2. Data: fetch live, one retry, drop empty values.
3. Model: demand score = 50 + 10 * YoY%, capped 0-100. Band: LOW < 40, WATCH < 70, HIGH >= 70.
4. Build: stdlib-only runner, 7 agents, each writes its own step.
5. Observe: alert on fetch failure or YoY drop over 5% for 2 runs.
6. Creative: name the offer. Buyer: hotel group revenue manager. Channel: LinkedIn + Slack.
7. Chief: decision and risk.

## Thinking skills (7)
Systems thinking; First-principles reasoning; Base-rate anchoring; Threshold triage; Trend momentum reasoning; Uncertainty quantification; Failure-mode analysis.

## Reuse check
Dataset URL: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tour_occ_ninat?format=JSON&lang=EN&geo=FR&unit=NR&nace_r2=I551-I553&c_resid=TOTAL&sinceTimePeriod=2020
