# Track 8 — Frontier Multi-Agent — Day 6 (2026-12-25, prototype)

Three prototypes, seven agents each, real data, one agent log per piece.
Prototype label applies: simulated local agents, no production traffic, no
client sign-off, no hosted service claim.

| Piece | Country | Industry | Dataset | Agents | Result |
|---|---|---|---|---|---|
| P16 | Kuwait | Restaurants | UCI Wine Quality (red), 1,599 rows | 7 | 217 high-quality (>=7); top 10 shortlisted |
| P17 | Bahrain | Marine / Cruise | Titanic (Vanderbilt titanic3), 891 rows | 7 | 342 survivors; top quintile survival 25/178 |
| P18 | Monaco | Medical AI | UCI Breast Cancer Wisconsin (Diagnostic), 569 rows | 7 | radius cutoff 14.805; 188 flagged, 166 true positives |

## Agents

research, data, model, build, observe, creative, chief. `agents.py` rejects an
unknown role and refuses a piece that is missing a role. Each run writes
`logs/agent_log_P1x.json` with role, action, output and status per step.

## Thinking skills used (7 across the 3 pieces)

Computational, Architecture, Scientific, Safety, Observation, Decision, Pareto.
- P16: Computational, Scientific
- P17: Architecture, Safety
- P18: Observation, Decision, Pareto

## Data

Data files are built, not committed: see `fetch_data.sh`, then
`python3 make_data.py raw data`. Without them the data tests skip with a message.

## Run

```
bash fetch_data.sh                 # writes data/winequality-red.csv, data/titanic.csv, data/wdbc.data
python3 runner.py                  # writes logs/agent_log_P16..P18.json and logs/results.json
python3 -m unittest discover -s tests   # 14 tests, no network
```

## Honest limits

- P16 quality threshold (>=7) is a buyer rule, not a trained model. Alcohol and
  volatile acidity are reported, not claimed as causes.
- P17 uses the historical Titanic labels. It is a triage illustration, not a
  rescue protocol and not a prediction for any real vessel.
- P18 uses mean radius only. Radius alone is a screen, not a diagnosis; no
  clinical validation was performed.
- No hosted URL, no Docker daemon, no live Grafana. BLOCKED-TOOL for this track.

## Data provenance

- UCI Wine Quality (red), Cortez et al. 2009, https://archive.ics.uci.edu/dataset/186/wine+quality
- Titanic (Vanderbilt titanic3), https://hbiostat.org/data/
- UCI Breast Cancer Wisconsin (Diagnostic), https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic