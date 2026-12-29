# Track 08 - Day 11 (2026-12-29) - P36 ENGINESLOT-EU - PROTOTYPE

Labelled **PROTOTYPE**. EU fleet engine health and maintenance-slot gate. Code in `day11/p36_eu_engineslot/`, tests in `day11/tests/test_p36.py`, fetch in `day11/fetch_d11.py`.

## Five thinking skills used
1. Decomposition - split RUL into raw sensor levels, early-life delta (current minus first-5-cycle mean) and recent delta (current minus last-5-cycle mean).
2. Pattern recognition - FD001 has one operating condition and one fault mode; drop constant sensors and read the degradation trend across cycles.
3. Expected value - a maintenance slot is booked when predicted RUL crosses 45 cycles; score the gate on hits, false flags and misses, not RMSE alone.
4. Iterative refinement - raw sensors alone gave RMSE 21.89; adding early and recent deltas cut it to 17.90 and the NASA asymmetric score to 295.88.
5. Scenario planning - the frozen-sensor adversarial check simulates a stuck sensor: freezing sensor 9 lifts RMSE from 17.90 to 18.18 cycles, a small but real loss.

## Key insight
Ridge regression on 15 non-constant sensors plus early and recent deltas predicts FD001 RUL at RMSE 17.90 cycles, MAE 14.24, NASA asymmetric score 295.88. At the 45-cycle window the gate flags 25 of 100 units, all 25 are true window hits (28 true in window, 3 missed, 0 false flags).

## Decision
GO: offer ENGINESLOT-EU at EUR 6,200 per fleet. Next step: test on FD002-FD004 (multiple operating conditions) before a fleet pilot.

## Risk killed
Killed a fixed-interval maintenance calendar and a constant-RUL forecast (best constant 80 cycles gives RMSE 41.80). Drift check covers 21 sensors and finds the top drift sensor 4 at +0.46% between the first and last 30 test cycles.

## Dataset
NASA C-MAPSS Turbofan Engine Degradation Simulation, FD001 (Saxena et al. 2008), NASA open data, public domain (CC0). URL: `https://data.nasa.gov/docs/legacy/CMAPSSData.zip`. Rows: 20,631 train, 13,096 test, 100 test units with RUL.

## Links
- Day summary: [day11.md](../../day11.md)
- Pipeline: [pipeline.py](../../day11/p36_eu_engineslot/pipeline.py)
- Tests: [test_p36.py](../../day11/tests/test_p36.py)
