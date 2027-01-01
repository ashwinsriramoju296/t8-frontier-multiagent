# Track 8 - Day 15 (2027-01-02) - PROTOTYPE

**PROTOTYPE.** Three local multi-agent prototypes. No hosted URL exists (BLOCKED-TOOL).

- Track: AI-First Frontier Engineering Multi-Agent (Track 8, Day 15)
- Owner: Ashwin Sriramoju (GitHub ashwinsriramoju296)
- Repo: https://github.com/ashwinsriramoju296/t8-frontier-multiagent/tree/main/day15
- Saved account skill applied: ponytail (smallest complete change, plain explanation)

## Pieces
| Piece | Country | Industry | Domain | Dataset and number read 2027-01-02 | Pricing (EUR) |
|---|---|---|---|---|---|
| [p1](p1_france_hotelwatch/README.md) | France | 13. Hotel | Marine, Luxury, Travel | Eurostat tour_occ_ninat: 2025 = 471,652,349 nights | 3,900 setup + 450/month |
| [p2](p2_germany_ranwatch/README.md) | Germany | 40. 5G / Open RAN | Telecom, Chip, Hardware | World Bank IT.CEL.SETS.P2: 2025 = 126.55 per 100; IT.NET.USER.ZS: 2025 = 94.58% | 4,200 setup + 520/month |
| [p3](p3_italy_hydrowatch/README.md) | Italy | 59. Hydrology | Bio, Medical, Water | World Bank ER.H2O.INTR.PC: 2022 = 3,092.50 m3 per capita | 3,600 setup + 400/month |

No industry + country pair repeats days 12-14 (56, 57, 58, 55, 29, 18, 9, 43, 47).

## Structure (each piece)
- `runner.py` + `pipeline.py`: 7 agents in order: Research, Data, Model, Build, Observe, Creative, Chief. Stdlib only. One retry per fetch.
- `agent_log_p<N>.json`: one step per agent with role, input, action, output, status.
- `test_p<N>.py`: 8 offline tests on the committed log and README.
- `Dockerfile`, `grafana.json`, `schema.json`: proof files.
- Skill entry: `skills/track-08/d15_p<N>_*.md`.

## Tests (run from a fresh clone)
```
python3 -m unittest discover -s day15/p1_france_hotelwatch -p "test_p1.py"
python3 -m unittest discover -s day15/p2_germany_ranwatch -p "test_p2.py"
python3 -m unittest discover -s day15/p3_italy_hydrowatch -p "test_p3.py"
```
24 tests total (8 per piece), all pass.

## Untested on this day
Docker build not run (no Docker daemon in VM). No live Grafana or hosted endpoint.

## Channel
LinkedIn + Slack.
