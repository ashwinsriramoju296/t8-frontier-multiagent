# P3 CLINTRIAGE-MC - grounded referral triage, Monaco

- Archetype client: Monaco private cardiology clinic, triage desk lead (no name given)
- Industry: Hospital / Healthcare
- Country: Monaco (EU clinical data)
- Client stack: Python 3.12 standard library, one batch job per referral list, JSON queue for the desk, EUR invoice
- Problem: the desk ranks new referrals by a single marker. They want a scored queue and proof that the score beats that marker on the same patients, with the misses shown.
- Code built: `clf.py` (parser, standardiser, logistic regression by gradient descent, AUROC, metrics, oldpeak baseline), `pipeline.py` (7 agents, Chief decision, agent log)
- Dataset: UCI Heart Disease, Cleveland processed, UCI ID 45, 14 columns, 303 rows. Licence: CC BY 4.0. URL: `https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data`. Rows got: 303, 6 dropped for `?` in ca/thal, 297 used, 137 positives. Pull: 2026-12-27T08:35:07Z.
- Tests passed: 8 of 8 in `tests_d09/test_p3.py`
- Skill file: [day09-frontier-multiagent.md](../../skills/track-08/day09-frontier-multiagent.md)
- Thinking skills (8): second-order thinking, base rates, decision theory, calibration, information asymmetry, falsification, constraint removal, red teaming
- Key insight: on 99 held-out patients the stdlib logistic model reaches AUROC 0.9066 and sensitivity 0.80; the stated `oldpeak >= 1.0` baseline on the identical rows reaches AUROC 0.7874 and sensitivity 0.6667. The baseline misses 15 of 45 positives, the model misses 9.
- Decision made: GO at EUR 2,100/month per clinic desk.
- Risk killed: the single-marker screen as the triage rule.
- Limit stated: `ca` and `thal` are downstream tests, so this is referral triage, not a first-visit screen. Rows with `?` are dropped, never filled.
- MCPs used: GitHub (commit), Notion (day page). Data pulled over HTTPS, not an MCP.
- Price line: EUR 2,100/month per clinic desk.

Run: `python3 fetch_d09.py && python3 d09_p3_monaco_clintriage/pipeline.py`
