# P35 SEPSISGATE-BH - Bahrain ward sepsis early-warning gate

- Archetype client: Bahrain hospital ward sepsis quality lead (no name given)
- Industry: 57 Medical AI
- Country: Bahrain
- Price: BHD 2,600 per ward
- Problem: a ward needs one honest hourly early-warning gate that alarms before the labelled sepsis onset and shows its false alarm load, not a black-box score.
- Code: `sepsis.py` (load + forward-fill, SIRS+MAP score 0-5, alarm gate, AUROC, drift check, normal-stay adversarial check), `p35_steps.py` (six agent steps), `pipeline.py` (7 agents, Chief, log), fetch is `../fetch_d11.py`
- Dataset: PhysioNet Computing in Cardiology Challenge 2019, Sepsis Early Warning (training set A, first 60 stays p000001-p000060). Licence: Open Data Commons Attribution License v1.0. URL: `https://physionet.org/files/challenge-2019/1.0.0/training/training_setA/`. Stays: 60, rows: 2,310, sepsis stays: 11.
- Gate rule: hourly SIRS+MAP score 0-5 (HR>90, Temp>38 or <36, Resp>20, WBC>12 or <4, MAP<65). Alarm at score >= 3 for 2 consecutive hours. Detection = first alarm before the labelled onset hour (ICULOS); lead time = onset hour minus alarm hour. False alarm rate = hours where the 2-hour alarm condition holds and SepsisLabel is 0 divided by all SepsisLabel 0 hours.
- Result: 4 of 11 septic stays alarmed early (p000009 239 h, p000018 111 h, p000042 48 h, p000053 8 h): mean lead 101.5 h, median 79.5 h, all 4 at least 6 h before onset; 7 missed, 0 late. False alarm rate 10.89% (240 of 2,204 non-sepsis hours); 16 of 49 non-septic stays alarm. AUROC of the hourly score 0.5535. Drift (30 vs 30 stays): 6 vs 5 septic, 2 vs 2 early detections, 9 vs 7 false-alarm stays, HR gap 5.54 bpm. Adversarial: all-normal stay scores 0 (no alarm), 3-abnormality stay scores 3 (alarm), passed=true.
- Tests: 6 of 6 in `day11/tests/test_p35.py`
- Thinking skills (5): base rates, decision theory, falsification, information asymmetry, red teaming
- Key insight: a stated SIRS+MAP rule alarms 4 of 11 septic stays with a median 79.5 h lead and a visible 10.89% hourly false alarm load; the value is the lead time and a visible alarm, not the 0.5535 AUROC.
- Decision made: GO at BHD 2,600 per ward.
- Risk killed: a silent-ward screen that waits for the onset label, and a black-box score with no false alarm number.
- MCPs used: GitHub, Notion, Linear, Jira, Slack, Hugging Face, Google Drive (googledrive_pear-medina), Google Docs, Google Calendar, Google Tasks, Gmail, NASA, Tavily. Google Drive account googledrive_cerin-indeed returned a permission error and was not used.
- Price line: BHD 2,600 per ward.

Run: `python3 day11/fetch_d11.py && python3 day11/p35_bahrain_sepsisgate/pipeline.py`
