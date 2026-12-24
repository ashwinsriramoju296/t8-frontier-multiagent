# Track 8 — Frontier Multi-Agent — Day 5 (2026-12-24, rotation B)

Three prototypes, seven agents each, real data, agent log per piece.
Prototype label applies: no production traffic, no client sign-off.

| Piece | Country | Industry | Dataset | Agents | Result |
|---|---|---|---|---|---|
| P13 | Monaco | Space/Mission Control | NASA NeoWs live feed, 2026-12-24 | 7 | 5 objects triaged: 0 P1, 1 P2, 4 P3; nearest 33342 (1998 WT24) at 39.4 lunar distances, hazardous, tier P2 |
| P14 | EU | Medical AI | MIT-BIH 101 + 102 annotations | 7 | 14 five minute segments, 4 flagged (rate or rhythm); worst is bed 102 at minute 30, cv 0.633 |
| P15 | Kuwait | Bioinformatics/Genomics | Tox21 real excerpt, 100 compounds in repo (300 run locally) | 7 | 15 single receptor candidates; NR-AhR 11, NR-AR 1, NR-Aromatase 1, NR-ER 1, NR-PPAR-gamma 1; TOX14833 tops the clean list |

## Agents

research, data, model, build, observe, creative, chief. `agents.py` rejects an
unknown role and refuses a piece that is missing a role. Each run writes
`logs/agent_log_P1x.json` with role, action, output and status per step.

## Data

Data files are built, not committed: see the commands at the top of `make_data.py`,
then `python3 make_data.py raw data`. Without them the data tests skip with a message.

## Run

```
python3 runner.py                        # writes logs/agent_log_P13..P15.json and logs/results.json
python3 -m unittest discover -s tests    # 16 tests, no network
```

## Honest limits

- P13 tier cuts (5 lunar, 20 lunar) are a first guess for a port duty officer, not a validated threshold.
- P14 uses the published beat annotations, not a detector, on purpose: this piece is about fleet triage, not QRS detection. The detector piece is Track 7 day 5.
- P15 shortlist is a screening aid. It is not a toxicity claim and it is not a repurposing claim.
- No hosted URL, no Docker daemon, no live Grafana. These stay BLOCKED-TOOL for this track.

## Data provenance

- NASA NeoWs: https://api.nasa.gov/neo/rest/v1/feed?start_date=2026-12-24&end_date=2026-12-25, fetched 2026-12-24 02:32 UTC
- MIT-BIH Arrhythmia Database v1.0.0: https://physionet.org/files/mitdb/1.0.0/
- Tox21: https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz
