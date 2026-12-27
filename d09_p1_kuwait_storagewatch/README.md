# P1 STORAGEWATCH-KW - remote tank-farm failure watch, Kuwait

- Archetype client: independent Kuwait terminal operator, tank-farm reliability engineer (no name given)
- Industry: Oil / Energy Storage
- Country: Kuwait
- Client stack: Python 3.12 standard library, systemd timer every 06:00 AST, NASA POWER HTTPS JSON, JSON alert payload to the duty manager, KWD invoice
- Problem: a coastal tank farm with no on-site weather station learns about corrosion, bund flooding and lifting wind after the fact. The team wants one daily watch with a stated threshold, an owner per subsystem and an honest "feed is stale" state.
- Code built: `model.py` (5 physical threshold rules, fill-value handling, fallback), `pipeline.py` (7 agents, Chief decision, agent log), fetch is `../fetch_d09.py`
- Dataset: NASA POWER API, daily point data (MERRA-2 based), Ahmadi 29.0769N 48.0838E, 2026-11-01..2026-12-26. Licence: NASA open data, public domain. URL: `https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,RH2M,WS2M,PRECTOTCORR,ALLSKY_SFC_SW_DWN&community=RE&longitude=48.0838&latitude=29.0769&start=20261101&end=20261226&format=JSON`. Rows got: 56. Pull: 2026-12-27T08:35:06Z.
- Tests passed: 9 of 9 in `tests_d09/test_p1.py`
- Skill file: [day09-frontier-multiagent.md](../../skills/track-08/day09-frontier-multiagent.md)
- Thinking skills (8): first principles, systems thinking, inversion, bottleneck analysis, feedback loops, trade-off analysis, pre-mortem, scenario planning
- Key insight: 13 of 280 feed cells were NASA fill (-999), all at the end of the window. A silent feed would have shown CLEAR. The watch must show "12 valid of 14 days, reduced confidence" and the fallback must return INSUFFICIENT_FEED, not a clean bill.
- Decision made: GO at KWD 2,400/month per tank farm. Current state WATCH, period peak 55/100 on 2026-12-01 (RH 65%+ and 6.48 mm rain).
- Risk killed: the assumption that a missing row means a safe day, and the single-hour alert.
- MCPs used: GitHub (commit), Notion (day page). Data pulled over HTTPS, not an MCP.
- Price line: KWD 2,400/month per tank farm.

Run: `python3 fetch_d09.py && python3 d09_p1_kuwait_storagewatch/pipeline.py`
