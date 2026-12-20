# DATA - provenance of every dataset used

No synthetic data. No invented metrics. Each file below was downloaded from the
source named in inventory.md on 2026-12-20 by `scripts/fetch_data.py`.

| File (after fetch) | Source URL | Inventory ref | Size |
|---|---|---|---|
| `data/neows_feed.json` | `https://api.nasa.gov/neo/rest/v1/feed?start_date=2026-12-20&end_date=2026-12-21&api_key=DEMO_KEY` | #5 NASA NeoWs API | 13 KB |
| `data/100.hea` | `https://physionet.org/files/mitdb/1.0.0/100.hea` | #14 PhysioNet MITDB | 143 B |
| `data/100.dat` | `https://physionet.org/files/mitdb/1.0.0/100.dat` | #14 PhysioNet MITDB | 1.9 MB |
| `data/100.atr` | `https://physionet.org/files/mitdb/1.0.0/100.atr` | #14 PhysioNet MITDB | 4.5 KB |
| `data/tox21.csv` | `https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz` (the same file DeepChem `dc.molnet.load_tox21()` loads) | #17 Tox21 | 513 KB, 7831 rows |

The data is fetched, not committed: `100.dat` is binary and `tox21.csv` is 513 KB
of text. `scripts/fetch_data.py` uses only `urllib` and `gzip`.

Licences: NASA data is public domain. PhysioNet MIT-BIH is released under the
Open Data Commons Attribution Licence (ODC-By 1.0); keep this attribution on
reuse. The DeepChem Tox21 file follows the Tox21 public release terms.

Re-fetch by hand:

```bash
curl -sL "https://api.nasa.gov/neo/rest/v1/feed?start_date=2026-12-20&end_date=2026-12-21&api_key=DEMO_KEY" -o data/neows_feed.json
for f in 100.hea 100.dat 100.atr; do curl -sL "https://physionet.org/files/mitdb/1.0.0/$f" -o "data/$f"; done
curl -sL "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz" -o /tmp/tox21.csv.gz && gzip -dc /tmp/tox21.csv.gz > data/tox21.csv
```

No dataset repeats across the three pieces. Datasets #5, #14 and #17 are three
different entries of the 26-item inventory.
