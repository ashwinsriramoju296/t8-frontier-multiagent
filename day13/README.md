# Track 8 - Day 13 (2026-12-31) - PROTOTYPE

**PROTOTYPE.** Three local multi-agent prototypes. No hosted URL exists (BLOCKED-TOOL).

- Track: AI-First Frontier Engineering Multi-Agent (Track 8, Day 13)
- Owner: Ashwin Sriramoju (GitHub ashwinsriramoju296)
- Repo: https://github.com/ashwinsriramoju296/t8-frontier-multiagent/tree/main/day13
- Skill applied: ponytail (smallest complete change, plain explanation)

## Pieces
| Piece | Country | Industry | Dataset | Pricing | Live run |
|---|---|---|---|---|---|
| [p1](p1/README.md) | Kuwait | Water / Desalination | NASA POWER Daily API + World Bank ER.H2O.FWTL.K3 | KWD 3,800 setup + KWD 420/month | score 50.4, WATCH |
| [p2](p2/README.md) | Bahrain | Surveillance / Flight Tracking | Open-Meteo Forecast API (Manama) + OpenSky Network REST API | BHD 3,200 setup + BHD 380/month | score 69.6, HIGH |
| [p3](p3/README.md) | Monaco | Race Tracks / F1 | Open-Meteo Forecast + Air Quality (Monaco) + NASA POWER Daily | EUR 6,500 setup + EUR 750/month | score 84.2, HIGH |

No industry + country pair repeats. No dataset from days 10-12 is reused.

## Structure (each piece)
- `runner.py`: 7 agents in order: Research, Data, Model, Build, Observe, Creative, Chief. Stdlib only. One retry per fetch.
- `agent_log_p<N>.json`: one step per agent with role, input, action, output, status.
- `test_p<N>.py`: 7 offline tests on the committed log and README.
- `README.md`: problem, datasets with URLs, agents, tests, 7 thinking skills, insight/decision/risk, pricing.
- `Dockerfile`, `grafana.json`, `schema.json`, `BLOCKED-TOOL.md`: blocker proof files.
- Skill entry: `skills/track-08/SKILL.md`.

## Tests (run from a fresh clone)
```
python3 -m unittest discover -s day13/p1 -p "test_p1.py"
python3 -m unittest discover -s day13/p2 -p "test_p2.py"
python3 -m unittest discover -s day13/p3 -p "test_p3.py"
```
21 tests total, all pass. Reported count: 21/21.

## Thinking skills (7 per piece)
- P1: Systems thinking; First-principles reasoning; Base-rate anchoring; Threshold triage; Feedback loops; Uncertainty quantification; Failure-mode analysis
- P2: Anomaly detection; Bayesian updating; Track correlation; False-positive control; Scenario simulation; Coverage gap analysis; Escalation economics
- P3: Scenario simulation; Risk decomposition; Weather-window modeling; Crowd-density reasoning; Decision theory; Constraint mapping; Trade-off analysis

## BLOCKED-TOOL (logged once per piece)
- Hosted URL: no hosting tool; no public URL claimed. Proof: Dockerfile, grafana.json, schema.json.
- Docker daemon: none in VM. Proof: Dockerfile.
- Live Grafana write: Grafana not connected. Proof: grafana.json.
- Neon deploy: Neon not connected. Proof: schema.json.

## Channel
LinkedIn + Slack.
