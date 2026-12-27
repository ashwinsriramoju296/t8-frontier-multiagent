# P2 YARDLOGIC-BH - maintenance triage worklist, Bahrain

- Archetype client: Bahrain yacht refit yard and car-yacht dealer, service manager (no name given)
- Industry: Yacht / Car-Yacht Dealing or Manufacturing
- Country: Bahrain
- Client stack: Python 3.12 standard library, `http.server` handler on the yard LAN, browser or mobile page calls `/worklist`, BHD invoice
- Problem: the service desk ranks jobs by who shouted last. They want a ranked worklist from sensor rows they already log, with an action per asset and a measured failure rate per band.
- Code built: `triage.py` (4 stated physics rules, 0-100 score, P1-P4 bands, lift), `httpd.py` (stdlib HTTP handler), `pipeline.py` (7 agents, Chief decision, agent log)
- Dataset: AI4I 2020 Predictive Maintenance Dataset, UCI Machine Learning Repository ID 601. Licence: CC BY 4.0. URL: `https://archive.ics.uci.edu/static/public/601/ai4i+2020+predictive+maintenance+dataset.zip`. Rows got: 10000, 339 with `Machine failure=1`. Pull: 2026-12-27T08:35:07Z.
- EngineAD note: the EngineAD release at `https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/TX13P1` ships 25 pickle files of 115-488 MB each. Too big for this run window, so AI4I 2020 was used. The DOI is cited, not used.
- Tests passed: 9 of 9 in `tests_d09/test_p2.py`, including a live HTTP round trip on an ephemeral port
- Skill file: [day09-frontier-multiagent.md](../../skills/track-08/day09-frontier-multiagent.md)
- Thinking skills (8): analogical thinking, pattern recognition, decomposition, abstraction, constraint removal, iterative refinement, expected value, red teaming
- Key insight: no training is needed. Four stated physics rules put 487 of 10000 assets in P1 with a 19.51% failure rate against a 3.39% base, a 5.75x lift. The P3 band (11.55%) edges above P2 (10.68%), so bands are ordered by score, not perfectly by outcome; that is reported, not hidden.
- Decision made: GO at BHD 780/month per yard. Top asset UDI 503 (L47682), score 100, TWF action.
- Risk killed: the model-training plan and the single failure flag; the worklist shows the mode and the action instead.
- MCPs used: GitHub (commit), Notion (day page). Data pulled over HTTPS, not an MCP.
- Price line: BHD 780/month per yard.

Run: `python3 fetch_d09.py && python3 d09_p2_bahrain_yardlogic/pipeline.py`
