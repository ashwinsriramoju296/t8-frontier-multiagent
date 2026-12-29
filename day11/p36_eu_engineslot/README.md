# P36 ENGINESLOT-EU - EU fleet engine health and maintenance-slot gate

- Archetype client: EU airline fleet maintenance planning lead (no name given)
- Industry: 27 Aerospace
- Country: EU
- Price: EUR 6,200 per fleet
- Problem: a maintenance planner needs a per-engine remaining useful life (RUL) number and a short list of engines that cross the maintenance window in time to book a slot. A fixed calendar misses early-degrading engines.
- Code: `cmapss.py` (loader, grouper, sensor/early/recent features, ridge regression, RUL evaluation, NASA asymmetric score, flagged slots, drift check, frozen-sensor adversarial check), `p36_steps.py` (six agent steps), `pipeline.py` (7 agents, Chief, log), fetch is `../fetch_d11.py`
- Dataset: NASA C-MAPSS Turbofan Engine Degradation Simulation, FD001 (Saxena et al. 2008). Licence: NASA open data, public domain (CC0). URL: `https://data.nasa.gov/docs/legacy/CMAPSSData.zip`. Rows: 20,631 train, 13,096 test, 100 test units with RUL.
- Gate rule: ridge regression (L2 = 1.0) on 15 non-constant sensors plus (current minus first-5-cycle mean) and (current minus last-5-cycle mean); training RUL capped at 125 cycles. Predict RUL at each test unit last cycle. Flag a unit when predicted RUL <= 45 cycles. Slot window = last observed cycle + predicted RUL +/- 10 cycles. True window = RUL_FD001.txt value <= 45 cycles.
- Result: RMSE 17.90 cycles, MAE 14.24, NASA asymmetric score 295.88, max abs error 47.68. 25 of 100 units flagged: 25 hits, 0 false flags, 3 missed; 28 units truly in the 45-cycle window. Example flagged unit 20: last cycle 184, predicted RUL 14.1, true 16, slot window [188, 208]. Drift check: 21 sensors, top drift sensor 4 at +0.46%. Adversarial: freezing sensor 9 at first-cycle value lifts RMSE from 17.90 to 18.18 (+0.27), passed=true.
- Tests: 6 of 6 in `day11/tests/test_p36.py`
- Thinking skills (5): decomposition, pattern recognition, expected value, iterative refinement, scenario planning
- Key insight: raw sensor levels plus early and recent deltas cut RMSE from 21.89 (raw only) to 17.90 and give a 25-unit slot list with zero false flags at the 45-cycle window.
- Decision made: GO at EUR 6,200 per fleet.
- Risk killed: a fixed-interval maintenance calendar and a constant-RUL forecast (best constant 80 cycles: RMSE 41.80).
- MCPs used: GitHub, Notion, Linear, Jira, Slack, Hugging Face, Google Drive (googledrive_pear-medina), Google Docs, Google Calendar, Google Tasks, Gmail, NASA, Tavily. Google Drive account googledrive_cerin-indeed returned a permission error and was not used.
- Price line: EUR 6,200 per fleet.

Run: `python3 day11/fetch_d11.py && python3 day11/p36_eu_engineslot/pipeline.py`
