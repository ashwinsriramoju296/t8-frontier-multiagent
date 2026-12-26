# Track 08 — Frontier Multi-Agent Engineering — skill file

Run 20 days. Each day: 3 prototypes. Each prototype is a working 7-agent pipeline over a real public dataset.
Industry and country must not repeat within the day. Datasets must not repeat within the week.

## Fixed 7-agent shape (every prototype)
1. Research — scope, buyer, thresholds, dataset licence/URL.
2. Data — load live or from a committed live sample; summarise real numbers.
3. Model — the scoring logic (risk, CV rules, statistics). No invented numbers.
4. Build — output payload with a named schema version and the local currency.
5. Observe — data quality: gaps, nulls, coverage, publication lag.
6. Creative — one buyer-facing line with real counts/values.
7. Chief — decision (GO/NO-GO), risk killed, next action, buyer archetype, price.

Each role writes one step to `agent_log_p<N>.json` with `role`, `input`, `action`, `output`, `status`.
Every log has 7 non-empty steps. The Chief step ends with decision, risk killed, next action.

## Rules
- Python stdlib only, runnable from a clean clone with one command (`python3 day08/run_all.py`).
- Commit the live sample so tests and reruns are offline and deterministic; `--live` refetches.
- Real unit tests per piece. Report the exact pass count from a fresh clone.
- Show deployable shape with Dockerfile, grafana.json and schema.json per piece.
- Name at least 7 thinking skills per piece (from the track list) in the piece and the tracker.
- Log a missing tool/key once as BLOCKED-TOOL and continue with the next piece.

## Day 8 (2026-12-26) assets
- P1 AIRGUARD-KW — Observability / Security, Kuwait, KWD — Open-Meteo Air Quality API.
- P2 SHELFVISION-BH — Computer Vision, Bahrain, BHD — Open Food Facts API v2 product endpoint + pack-front images.
- P3 FXSENTRY-MC — GenAI, Monaco, EUR — ECB euro FX reference rates via Frankfurter API.
