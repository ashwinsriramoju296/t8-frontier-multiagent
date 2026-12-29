# Track 08 - Day 11 (2026-12-29) - P34 BATTGATE-KW - PROTOTYPE

Labelled **PROTOTYPE**. Kuwait EV fleet battery warranty gate. Code in `day11/p34_kuwait_battfade/`, tests in `day11/tests/test_p34.py`, fetch in `day11/fetch_d11.py`.

## Five thinking skills used
1. First principles - start from discharge capacity per cycle and the 80% nominal SOH line, not a fleet-average warranty curve.
2. Systems thinking - a battery is one cell, one cycler channel, one fade curve; the fleet is the sum of cell residuals.
3. Calibration - fit each cell's own linear fade on cycles 2..100 and set the alarm margin at 5% of its early reference capacity.
4. Pre-mortem - ask how the gate fails: a noisy channel or a single outlier cycle; kill it with a stated quality filter (cycles >= 100, reference 0.9-1.2 Ah, max <= 1.2 Ah) and an injected-drop adversarial check.
5. Trade-off analysis - a tight margin raises false alarms; report hits, misses and false alarms together at the 5% operating point.

## Key insight
A per-cell fade-curve residual gate flags 90 of 94 monitored cells, catches 79 of 81 cells that reach 0.88 Ah with a median lead of 144 cycles, and reacts to a -0.08 Ah injected step on a clean cell. A fleet-average warranty date would hide those early-knee cells.

## Decision
GO: offer BATTGATE-KW at KWD 3,800 per fleet pilot.

## Risk killed
Killed a fleet-average battery health forecast and one warranty date for the whole fleet. The second metric (81 cells below 80% SOH at last cycle, median fade slope -0.0006 Ah/100 cycles), the cell-order drift check and the injected-drop check are logged in `agent_log_p34.json`.

## Dataset
MIT/Stanford/Toyota EV Battery Life dataset, Severson et al. 2019 (CC BY 4.0). Canonical URL `https://data.matr.io/1/projects/5c48dd2bc625d700019f3204`; canonical batch CSV returned an HTML landing page (exact error in provenance), so the fetch uses the processed metadata mirror of the same named dataset: `https://huggingface.co/datasets/fryabcfry/severson-2019-processed/resolve/main/metadata/severson_processed_metadata.zip?download=true` (114,314 cycle rows, 140 cells).

## Links
- Day summary: [day11.md](../../day11.md)
- Pipeline: [pipeline.py](../../day11/p34_kuwait_battfade/pipeline.py)
- Tests: [test_p34.py](../../day11/tests/test_p34.py)
