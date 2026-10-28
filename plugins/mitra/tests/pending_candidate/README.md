# Parked candidate tests

Ported from the Self-directed learner session's candidate package (package `mitra`, imports rewritten to `plugins.mitra`).
They are NOT collected by the normal test run (file names do not match `test*.py`). They fail because they exercise features of the
candidate's own `memory.py` that the live `plugins/mitra/memory.py` does not have: `RECENCY_BAND`, `MitraSQLProvider.ledger()`,
`search_expanded`, quarantine/status handling, and a `mitra` command line. Each failure is a to-do for a later wiring step, not a
defect in live code. Run them with:
    python -m unittest discover -s plugins/mitra/tests/pending_candidate -p "depth_*.py" -t .
