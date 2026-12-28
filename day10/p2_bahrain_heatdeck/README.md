# P2 HEATDECK-BH - Bahrain apron heat, wind and rain watch

- Archetype client: Bahrain airport or ground handler (no name given)
- Industry: Aviation
- Country: Bahrain
- Buyer archetype: Bahrain airport / ground-handler shift lead
- Problem: apron work stops for heat, wind and rain, but a heat-only alert misses the wind and rain days that also stop the shift. The lead needs one 0-7 score per day with an honest short-feed state.
- Code: `weather.py` (3 stated rules, score 0-7, fallback), `p2_steps.py` (six agent steps), `pipeline.py` (7 agents, Chief, log), fetch is `../fetch_d10.py`
- Dataset: Open-Meteo Historical Weather API, Manama Bahrain 26.0667N 50.5577E, daily 2026-11-01..2026-12-20 (Tmax, Tmin, precipitation, wind max). Licence: Open-Meteo data, CC BY 4.0 (non-commercial use free; attribution required). URL: `https://archive-api.open-meteo.com/v1/archive?latitude=26.0667&longitude=50.5577&start_date=2026-11-01&end_date=2026-12-20&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max&timezone=auto`. Rows got: 50, zero missing days. Pull: 2026-12-28T08:41:42Z.
- Result: thresholds HEAT Tmax>=35C, WIND>=25 km/h, RAIN>=5mm; 18 of 50 days carry a hazard (HEAT 7, WIND 10, RAIN 2); peak 4/7 WATCH on 2026-11-11 (WIND+RAIN); last day 2026-12-20 WATCH.
- Tests passed: 6 of 6 in `day10/tests/test_p2.py`
- Thinking skills (8): analogical thinking, pattern recognition, decomposition, abstraction, constraint removal, iterative refinement, expected value, red teaming
- Key insight: 12 of the 18 hazard days are wind or rain, not heat. A heat-only alert would miss two-thirds of the stop-work days in this window.
- Decision made: GO at BHD 650/month per ground-ops station.
- Risk killed: the heat-only alert and the untested short-feed case (fallback returns INSUFFICIENT_FEED).
- MCPs used: GitHub, Google Sheets, Notion, Linear, Jira, Slack.
- Price line: BHD 650/month per ground-ops station.

Run: `python3 day10/fetch_d10.py && python3 day10/p2_bahrain_heatdeck/pipeline.py`
