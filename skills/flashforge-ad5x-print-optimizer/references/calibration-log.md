# Calibration log

Append-only. One row per print. This is the only place a setting earns the right to become a habit.

## Row format

```
| date | model (size, class) | printer state (nozzle, spool, plate) | key parameters | prediction | actual | adjustment |
```

`prediction` is what you said before the print — time category, material estimate, support behaviour,
finish quality. `actual` is what happened, from a photo, a measurement or the user's report.
`adjustment` is the single change you would make next time.

## Rules

- No prediction written before the print → the row cannot teach anything. Write the prediction first.
- A row is an observation, not a rule. It becomes a heuristic only after repeating on a different
  model or a different spool, and only then may it move into `SKILL.md` or
  `support-and-waste-decisions.md`.
- Separate printer-specific, spool-specific and model-specific findings. "PETG welds at 0.18 mm on
  this machine" is printer+materials; "this statue's fingers break" is model-specific.
- Keep the parameters that were actually printed, not the ones you recommended.

## Rows

| date | model | printer state | key parameters | prediction | actual | adjustment |
|---|---|---|---|---|---|---|
| — | Shiva statue 73.7×71.2×100 mm, PLA, display | AD5X 0.4, PLA Basic, PEI | 0.20 mm, 3 walls, 15% gyroid, tree 30°, gap 0.18 | ~45 g, overnight, support only under arms/knees, faces clean | not printed yet | — |
