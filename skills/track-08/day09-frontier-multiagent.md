# Track 08 - Day 9 (2026-12-27) - Frontier Multi-Agent Engineering

Day 9 skill file. Code lives in `d09_p1_kuwait_storagewatch/`,
`d09_p2_bahrain_yardlogic/`, `d09_p3_monaco_clintriage/` and `tests_d09/`.

## Fixed 7-agent shape (every prototype)
Research, Data, Model, Build, Observe, Creative, Chief. Each role writes one
step to `agent_log_p<N>.json` with `role`, `input`, `action`, `output`, `status`.
The Chief step reads the six earlier logs and writes a decision, the risk it
killed, a next action, the buyer and a price line.

## Day 9 rules learned
1. Fetch the dataset and write provenance (name, licence, URL, row count, UTC
   pull time) before any model code. `fetch_d09.py` does this once for the day.
2. A published feed can be stale today. Count fill cells and publish the
   missing days; make the fallback return a status, never a quiet CLEAR.
3. State the physics or the clinical rule in the code, then measure it against
   the real labels. No invented lift, no invented AUROC.
4. Always print the baseline beside the model on the same rows. If the model
   does not win, the Chief says NO-GO.
5. Serve the worklist, do not just print it: a stdlib `http.server` handler
   turns a ranking into a queue the buyer can use.

## Day 9 pieces
- P1 STORAGEWATCH-KW - Oil / Energy Storage, Kuwait, KWD 2,400/month per tank farm - NASA POWER daily point API (public domain), 56 rows pulled 2026-12-27T08:35:06Z. Period peak 55/100 on 2026-12-01, today WATCH, 2 NODATA days. Tests 9/9. Skills: first principles, systems thinking, inversion, bottleneck analysis, feedback loops, trade-off analysis, pre-mortem, scenario planning.
- P2 YARDLOGIC-BH - Yacht / Car-Yacht Dealing, Bahrain, BHD 780/month per yard - AI4I 2020 (UCI 601, CC BY 4.0), 10000 rows. P1 band 487 assets, 19.51% failure rate, 5.75x base. HTTP worklist. Tests 9/9. Skills: analogical thinking, pattern recognition, decomposition, abstraction, constraint removal, iterative refinement, expected value, red teaming.
- P3 CLINTRIAGE-MC - Hospital / Healthcare, Monaco, EUR 2,100/month per clinic desk - UCI Cleveland heart disease (ID 45, CC BY 4.0), 303 rows, 297 used. Model AUROC 0.9066 vs baseline 0.7874 on the same 99 rows. Tests 8/8. Skills: second-order thinking, base rates, decision theory, calibration, information asymmetry, falsification, constraint removal, red teaming.

## Links
- Day summary: [day09.md](../../day09.md)
- P1: [pipeline.py](../../d09_p1_kuwait_storagewatch/pipeline.py)
- P2: [httpd.py](../../d09_p2_bahrain_yardlogic/httpd.py)
- P3: [clf.py](../../d09_p3_monaco_clintriage/clf.py)
