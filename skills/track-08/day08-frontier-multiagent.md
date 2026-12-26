# Track 08 — Day 8 (2026-12-26) — Frontier Multi-Agent Engineering

Day 8 skill file for Track 08. Day 8 assets live in `day08/`.

## Fixed 7-agent shape (every prototype)
Research, Data, Model, Build, Observe, Creative, Chief. Each role writes one step to
`agent_log_p<N>.json` with `role`, `input`, `action`, `output`, `status`. The Chief step
ends with a decision, a risk it killed, and a next action. No agent log is empty.

## Rules
- One command from a clean clone: `python3 day08/run_all.py` (offline samples; `--live` refetches).
- Real public dataset per piece, exact URL and committed live sample. No invented numbers.
- Real tests per piece. Day 8 result: 31/31 tests pass (P1 10/10, P2 10/10, P3 11/11).
- Deployable shape per piece: Dockerfile, grafana.json, schema.json.
- At least 7 thinking skills per piece, named in README, agent code, and master tracker.
- Log BLOCKED-TOOL once for missing tools (no Docker daemon, no hosted URL).

## Day 8 pieces
- P1 AIRGUARD-KW — industry 46 Observability / Security, Kuwait, KWD — Open-Meteo Air Quality API, Kuwait City. Buyer: Kuwait refinery / petrochemical HSE operations manager. Price: KWD 1,250/month per industrial site. Skills: first principles, systems thinking, inversion, bottleneck analysis, feedback loops, trade-off analysis, pre-mortem, scenario planning.
- P2 SHELFVISION-BH — industry 47 Computer Vision, Bahrain, BHD — Open Food Facts API v2 product endpoint + pack-front images. Buyer: Bahrain food importer / retail compliance lead. Price: BHD 490/month per importer. Skills: analogical thinking, pattern recognition, decomposition, abstraction, constraint removal, iterative refinement, expected value, red teaming.
- P3 FXSENTRY-MC — industry 48 GenAI, Monaco, EUR — ECB euro FX reference rates via Frankfurter API. Buyer: Monaco private bank / family office treasury desk. Price: EUR 1,900/month. Skills: second-order thinking, information asymmetry, time horizon, leverage points, decision matrix, steelmanning, antifragility, root cause.
