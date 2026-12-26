# Track 8 — Day 8 (2026-12-26) — Frontier Multi-Agent Engineering

Three working 7-agent pipelines. Each uses a real public dataset, writes `agent_log_p<N>.json`
with `role`, `input`, `action`, `output`, `status`, and has a real test suite.
Every piece ends with a Chief decision, a risk it killed, and a next action.

## Run (one command from a clean clone)

```bash
python3 day08/run_all.py          # committed live samples, offline, stdlib only
python3 day08/run_all.py --live   # fetch live data again from the public APIs
```

Output: 3 run payloads `day08/run_p1.json` / `run_p2.json` / `run_p3.json`,
agent logs `day08/agent_log_p1.json` / `p2` / `p3`, and the exact test count.

## Pieces

| # | Prototype | Industry | Country | Currency | Buyer archetype | Price |
|---|-----------|----------|---------|----------|-----------------|-------|
| 1 | AIRGUARD-KW | 46 Observability / Security | Kuwait | KWD | Kuwait refinery / petrochemical HSE operations manager | KWD 1,250/month per industrial site |
| 2 | SHELFVISION-BH | 47 Computer Vision | Bahrain | BHD | Bahrain food importer / retail compliance lead | BHD 490/month per importer |
| 3 | FXSENTRY-MC | 48 GenAI | Monaco | EUR | Monaco private bank / family office treasury desk | EUR 1,900/month |

### P1 AIRGUARD-KW (Kuwait, KWD)
- Dataset: **Open-Meteo Air Quality API** — Kuwait City (29.3759N, 47.9774E), hourly PM10, PM2.5, ozone, NO2, past 2 days + 3 forecast days.
  URL: https://air-quality-api.open-meteo.com/v1/air-quality?latitude=29.3759&longitude=47.9774&hourly=pm10,pm2_5,ozone,nitrogen_dioxide&past_days=2&forecast_days=3&timezone=Asia%2FKuwait
- Committed live sample (2026-12-26): 120 hours, PM10 mean 109.25 max 365.1 ug/m3, PM2.5 mean 55.71 max 98.3 ug/m3.
- Model: WHO 2021 24h thresholds (PM10 45, PM2.5 15). Hazard ratio = max(PM10/45, PM2.5/15), risk 0-100. Severe needs a 2-hour mean ratio >= 4.
- Result: peak 2026-12-24T14:00 (ratio 8.11, risk 100), 42 severe hours, 72 forecast hours with peak 2026-12-26T08:00 (ratio 6.55, risk 82).
- Key insight: public hourly air quality already gives a 72h dust-risk forecast with zero hardware; 2-hour persistence removes single-spike false alarms.
- Decision: GO pilot at KWD 1,250/month per site. Risk killed: private sensor-network build and single-hour alerting. Next: 14-day alert pilot with one refinery HSE team.
- Thinking skills (8): first principles, systems thinking, inversion, bottleneck analysis, feedback loops, trade-off analysis, pre-mortem, scenario planning.

### P2 SHELFVISION-BH (Bahrain, BHD)
- Dataset: **Open Food Facts API v2 product endpoint** + pack-front images (CC-BY-SA).
  URL: https://world.openfoodfacts.org/api/v2/product/{barcode}.json and https://world.openfoodfacts.org/data
- Committed live sample (2026-12-26): 8 real products with pack-front images (Nutella, Coca-Cola Original, Barilla Spaghetti Nº5, Twix glacé, Oreo Enrobed, Nutella, Maxi Tranches Complet, bueno).
- Model CV rules on real image features (mean RGB, red share, green share, image size): REVIEW if red share >= 0.40 on grade A-C, or green share >= 0.10 on grade D-E, or image side < 150 px, or image missing.
- Result: 8 scanned, 7 OK, 1 REVIEW (barcode 3245412567216 Maxi Tranches Complet, grade C, red share 0.495); 0 pack fronts show a green colour cue.
- Key insight: pack-front colour cues can contradict the nutrition grade; a simple colour + resolution CV check triages imports with no training labels.
- Decision: GO pilot at BHD 490/month per importer. Risk killed: custom CNN training and grade-only flagging. Next: audit 200 SKUs for one Bahrain importer.
- Thinking skills (8): analogical thinking, pattern recognition, decomposition, abstraction, constraint removal, iterative refinement, expected value, red teaming.
- Note: Open Food Facts search API needs a login; the product endpoint works with a User-Agent. The sample was built live from the product endpoint.

### P3 FXSENTRY-MC (Monaco, EUR)
- Dataset: **ECB euro foreign exchange reference rates via Frankfurter API**, EUR base vs USD, GBP, CHF, JPY.
  URL: https://api.frankfurter.dev/v1/2026-11-01..2026-12-24?base=EUR&symbols=USD,GBP,CHF,JPY
- Committed live sample (2026-12-26): 40 ECB fixing days, 2026-10-30 to 2026-12-24.
- Model: change %, annualised log-return volatility, max drawdown per pair.
- Result: EUR/USD 1.1172 to 1.0695 (-4.27%, vol 5.33%, max drawdown -5.23%); EUR/JPY highest vol 6.23%; EUR/GBP calmest 2.39%; verdict HEDGE_REVIEW.
- GenAI agent: template narrative generated from the stats table, then a traceability check rejects any number not in the stats table (all 15 numbers traced).
- Key insight: a deterministic narrative over ECB fixings with a number-traceability gate gives a useful monthly treasury brief without hallucinated FX levels.
- Decision: GO offer at EUR 1,900/month. Risk killed: free-form LLM prose and advice wording. Next: one monthly brief for a Monaco family-office treasury desk.
- Thinking skills (8): second-order thinking, information asymmetry, time horizon, leverage points, decision matrix, steelmanning, antifragility, root cause.

## Files per piece
`pipeline.py`, `sample_*.json` (committed live data), `Dockerfile`, `grafana.json`, `schema.json`.
Shared: `tests/test_p1.py`, `tests/test_p2.py`, `tests/test_p3.py`, `run_all.py`, `agent_log_p1..3.json`, `skills/track-08/SKILL.md`.

## Test result
`python3 day08/run_all.py` -> 31/31 tests pass (P1 10/10, P2 10/10, P3 11/11). See `run_output.txt`.

## BLOCKED-TOOL
- BLOCKED-TOOL: no Docker daemon in this VM, so no image build or push and no hosted URL. Dockerfiles, grafana.json and schema.json are committed as the deployable shape.
- BLOCKED-TOOL: Open Food Facts search API requires an account (search returned a login page); the public product endpoint was used instead.
