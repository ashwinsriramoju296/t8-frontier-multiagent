# P34 BATTGATE-KW - Kuwait EV fleet battery warranty gate

- Archetype client: Kuwait EV fleet warranty and battery reliability lead (no name given)
- Industry: 24 Automotive / EV
- Country: Kuwait
- Price: KWD 3,800 per fleet pilot
- Problem: a fleet warranty desk needs to see which cells are fading faster than their own fitted fade curve before the 80% state-of-health line. A fleet-average warranty forecast hides the early-fade cells.
- Code: `battery.py` (load, quality filter, linear fade fit, margin gate, drift check, adversarial drop check), `p34_steps.py` (six agent steps), `pipeline.py` (7 agents, Chief, log), fetch is `../fetch_d11.py`
- Dataset: MIT/Stanford/Toyota EV Battery Life dataset (Severson et al. 2019, Nature Energy, doi:10.1038/s41560-019-0356-8), Toyota Research Institute, 124 published cells, 140 cycler channels in the processed file. Licence: CC BY 4.0. Canonical URL: `https://data.matr.io/1/projects/5c48dd2bc625d700019f3204`.
- Fetch note: the canonical data.matr.io batch URL returned an HTML landing page (exact text in `data/d11/provenance.json` `canonical_error`), and the raw `.mat` batches are 1.7-3.2 GB HDF5 files. The fetch uses the processed metadata mirror of the same named dataset: `https://huggingface.co/datasets/fryabcfry/severson-2019-processed/resolve/main/metadata/severson_processed_metadata.zip?download=true` (cycles.jsonl, 114,314 rows, 140 cells). Rows written: 114,314. Pulled: see `data/d11/provenance.json`.
- Gate rule: drop cycle 0 and 1 (formation). Monitor cells with >= 100 cycles, early reference median Q in 0.9-1.2 Ah, max Q <= 1.2 Ah. Fit linear fade on cycles 2..100. Alarm at the first cycle > 100 where measured discharge capacity is below the fitted curve minus 5% of the cell early reference capacity. Warranty line: 0.88 Ah (80% of 1.1 Ah nominal).
- Result: 94 cells monitored, 90 alerts (79 hits, 2 misses, 10 false alarms), median lead 144 cycles, 27-750 cycle lead range; 81 of 94 cells below 80% SOH at last cycle; median fade -0.0006 Ah/100 cycles. Drift (47 vs 47 cells): -0.0007 vs -0.0003 Ah/100 cycles, slope gap 57.14%, health gap 0.0008. Adversarial: -0.08 Ah drop at cycle 666 of FastCharge_000001_CH16 raises an alarm at 666 (passed=true).
- Tests: 6 of 6 in `day11/tests/test_p34.py`
- Thinking skills (5): first principles, systems thinking, calibration, pre-mortem, trade-off analysis
- Key insight: a per-cell fade-curve residual gate catches 79 of 81 EOL cells before 0.88 Ah with a long median lead; a fleet-average warranty curve would hide early-knee cells.
- Decision made: GO at KWD 3,800 per fleet pilot.
- Risk killed: fleet-average battery health and a single warranty date for the whole fleet.
- MCPs used: GitHub, Notion, Linear, Jira, Slack, Hugging Face, Google Drive (googledrive_pear-medina), Google Docs, Google Calendar, Google Tasks, Gmail, NASA, Tavily. Google Drive account googledrive_cerin-indeed returned a permission error and was not used.
- Price line: KWD 3,800 per fleet pilot.

Run: `python3 day11/fetch_d11.py && python3 day11/p34_kuwait_battfade/pipeline.py`
