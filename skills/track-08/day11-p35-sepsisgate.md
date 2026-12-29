# Track 08 - Day 11 (2026-12-29) - P35 SEPSISGATE-BH - PROTOTYPE

Labelled **PROTOTYPE**. Bahrain ward sepsis early-warning gate. Code in `day11/p35_bahrain_sepsisgate/`, tests in `day11/tests/test_p35.py`, fetch in `day11/fetch_d11.py`.

## Five thinking skills used
1. Base rates - 11 of 60 real stays are septic; report early detections against that base, not against a balanced test set.
2. Decision theory - a ward alarm is an action at an hour; score 0-5 and alarm only when the score holds at 3+ for 2 consecutive hours.
3. Falsification - report missed stays and the hourly false alarm rate beside the early detections; do not hide the 7 misses.
4. Information asymmetry - only the 8 real vitals and ICULOS are used, forward-filled within a stay; no label leaks into the score.
5. Red teaming - run an all-normal synthetic stay (score 0, no alarm) and a 3-abnormality stay (score 3, alarm) to prove the gate reacts and stays silent.

## Key insight
A stated SIRS+MAP rule (HR>90, Temp>38 or <36, Resp>20, WBC>12 or <4, MAP<65) alarms 4 of 11 septic stays early with mean lead 101.5 h (median 79.5 h, min 8 h), all 4 at least 6 h before onset; false alarm rate is 10.89% of non-sepsis hours (16 of 49 non-septic stays). The score AUROC is 0.5535, so the value is the lead time and a visible alarm, not ranking.

## Decision
GO: offer SEPSISGATE-BH at BHD 2,600 per ward. Next step: run on full training_setA and hidden test set A before a ward pilot.

## Risk killed
Killed a silent-ward screen that waits for the onset label, and a black-box score with no false alarm number. Drift check (first 30 vs last 30 stays) shows HR gap 5.54 bpm and 1 septic stay difference; the gate still detects 2 early stays in each half.

## Dataset
PhysioNet Computing in Cardiology Challenge 2019, Sepsis Early Warning, training set A, first 60 stays p000001-p000060 (2,310 rows, 11 sepsis stays), Open Data Commons Attribution License v1.0. URL: `https://physionet.org/files/challenge-2019/1.0.0/training/training_setA/`.

## Links
- Day summary: [day11.md](../../day11.md)
- Pipeline: [pipeline.py](../../day11/p35_bahrain_sepsisgate/pipeline.py)
- Tests: [test_p35.py](../../day11/tests/test_p35.py)
