# Track 8 / Day 1 - Frontier Multi-Agent (3 pieces, 7 agents each)

Label: **PROTOTYPE**. Working Python, standard library only. Every number in the
agent logs is computed from the real data by the runners.

| Piece | Title | Primary industry | Fusion 2 | Fusion 3 | Country | Dataset (inventory #) |
|---|---|---|---|---|---|---|
| P1 | Impact-Energy Triage Board | Space | Satellite Communications | Radar Systems | Bahrain | NASA NeoWs API (#5) |
| P2 | Beat-Detection Audit | Bio Instrumentation | Hotel / Resorts | Telecommunication | Monaco | MIT-BIH Arrhythmia mitdb 1.0.0 (#14) |
| P3 | Chemical Hazard Triage Queue | Manufacturing | Oil | Fashion | EU | Tox21 (#17) |

## Quick start (fresh clone)

```bash
python3 scripts/fetch_data.py                              # pulls the 3 real datasets
python3 -m unittest discover -s tests -t . -v              # 32 tests
```

The data files are **not** in this repo (one is binary, one is 513 KB). The fetch
script downloads exactly the URLs listed in DATA.md. It needs network once.

## Run the pieces

```bash
python3 p1_neows/run.py     # writes reports/p1_report.json        (~2 s)
python3 p2_ecg/run.py       # writes reports/p2_report.json        (~15 s)
python3 p3_tox21/run.py     # writes reports/p3_report.json        (~85 s, 6 endpoints)
python3 scripts/build_agent_logs.py
```

## Results measured here

| Piece | Metric | Value |
|---|---|---|
| P1 | approaches scored / operator actions | 11 scored, 8 MONITOR, 3 RADAR-FOLLOWUP |
| P2 | sensitivity / PPV / F1, record 100, 150 ms window | 0.9463 / 0.9484 / 0.9474 |
| P3 | best held-out AUROC (NR-AhR) | 0.881 (precision 0.365 at a 0.5 cut) |

## Layout

```
p1_neows/screening.py      energy, risk index, rank triage
p2_ecg/wfdb212.py          format 212 signal + MIT annotation readers
p2_ecg/qrs.py              beat detector and scoring
p3_tox21/tox.py            SMILES n-grams, logistic regression, AUROC
tests/                     unittest suite, 32 tests
scripts/fetch_data.py      dataset downloader
scripts/build_agent_logs.py  writes agent_log_p1..p3.json from reports/
agent_log_p1..p3.json      7 agent steps per piece
reports/                   generated metrics
DATA.md                    provenance and licences
```

## Day 2 - 2026-12-21 (prototype)

| Piece | Title | Primary industry | Country | Dataset (inventory #) |
|---|---|---|---|---|
| P4 | Port Hazard Feed | Marine | Monaco | NASA NeoWs API (#5) |
| P5 | Catchment Fire Risk Board | Water | EU | NASA FIRMS (#6) |
| P6 | Component Health Board | Aviation | Kuwait | NASA C-MAPSS (#4) |

Quick start:
```
python3 scripts/fetch_data.py
python3 -m unittest discover -s tests -t . -v   # 50 tests
python3 p4_neows_port/run.py
python3 p5_firms_water/run.py
python3 p6_cmapss_health/run.py
```

## Limits

- Prototype only. Not for clinical, orbital-operations or regulatory use.
- P1 density is a stated assumption (3000 kg/m3 stony). A different density
  scales energy linearly and does not reorder the feed.
- P2 is tuned and scored on one record (100) of one database. Other patients,
  other leads and noisy ambulatory recordings are not tested.
- P3 at a 0.5 cut has precision 0.365. Only the ranking is claimed, not a
  yes/no safety verdict.
