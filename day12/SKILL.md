# Skill: Track 8 Day 12 Frontier Multi-Agent System

## Purpose
Run a 7-agent pipeline over one prototype (3 prototypes per day) and write one run report.

## Agents and jobs
1. **Research** - frame the buyer problem and cite the dataset (source + UTC pull time).
2. **Data** - validate rows, compute base stats.
3. **Model** - fit a baseline, holdout on the last point, compare to naive.
4. **Build** - turn model output into an alert/gate decision.
5. **Observe** - drift check (first-half vs second-half) and a second metric.
6. **Creative** - one-line insight headline.
7. **Chief** - read the six prior logs, write decision, risk killed, next action, buyer, price.

## Handoffs
Research -> Data -> Model -> Build -> Observe -> Creative -> Chief.
Each agent writes its own log file `agent_<name>.json` with role, input, action, output, status.
Chief reads all six earlier logs before writing. Orchestrator runs prototypes in order and writes `run_report.json`.

## 3-industry fusion
Industries (from locked 59 list, not renamed):
- Medical AI (industry 57)
- Bio Instrumentation
- Bioinformatics / Genomics
Shared buyer problem: a clinical/bio research lead needs early warning that a patient, sample or instrument is deteriorating before it becomes an adverse event.

## Thinking skills used (12)
first principles, systems thinking, calibration, pre-mortem, trade-off analysis, base rates, decision theory, falsification, information asymmetry, red teaming, decomposition, pattern recognition, expected value, iterative refinement, scenario planning.

## Pricing (country cycle)
- Kuwait (KWD): KWD 3,800/month
- Bahrain (BHD): BHD 2,600/month
- EU (EUR): EUR 6,200/month

## Failure handling
If a source fails, log BLOCKED-TOOL once and ship deeper work without it. Hosted URL / live Grafana / Docker / Neon are BLOCKED-TOOL for this track.
