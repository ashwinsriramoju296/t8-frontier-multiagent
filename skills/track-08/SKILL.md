# Skill - Track 8: Frontier System in One Day, Three Ways

Use this skill when a buyer needs a first honest number on a frontier signal,
not a demo: a risk board, a sensor audit or a hazard queue, built and scored in
one day from a public dataset.

## Steps

1. Pick the dataset first, from the locked inventory. Read its format before you
   write any model code.
2. Write a decoder or loader with the standard library only. If the format fights
   back, the parser is the piece.
3. Define the metric before the model. Sensitivity and PPV for a detector, AUROC
   for a rare-positive screen, a stated energy model for a risk board.
4. Make the threshold local, not global. One artifact must not silence the run.
5. Score against the reference labels. Report the number you got, including the
   misses.
6. Turn the ranking into an action two different teams can take today.
7. Write the limits in the same document as the result.

## Thinking skills this skill applies

Computational, Architecture, Scientific, Safety, Observation, Decision, Pareto.

## Failure modes

- Global threshold on a noisy signal: detected 1 beat in 2273.
- Reporting AUROC only when positives are rare: precision 0.36 is hidden.
- Absolute risk thresholds on a quiet day: nothing ever fires, the board is dead.
- Tuning on the test split: split first, then train.
