# Agents

Testing and corrective-engineering agent work, plus a catalog of the agents, skills and guardrails it draws on.

| Path | What it is |
|---|---|
| `aegis/AEGIS.md` | The AEGIS v1.2 agent spec (kernel K1 to K10, modes, evidence labels, verdict rules, learning, harness guardrails G01 to G40) |
| `aegis/tools/` | Deterministic helpers: evidence ledger, release gate, spec linter, learn-ledger validator, guardrail checks, eval grader |
| `aegis/tests/` | Unit tests for the helpers and the spec |
| `aegis/evals/scenarios.jsonl` | 10 behavioral scenarios. Not yet run against a live model |
| `aegis/FINDINGS.md` | Defects found in AEGIS v1.0 and how they were fixed |
| `aegis/learn/` | Learn-ledger template (adapted from the Dropbox Learn Residues format) |
| `library/CATALOG.md` | What was found, where, and how deeply it was read |
| `library/rules/` | Guardrail registry (`guardrails.json`, rendered to `GUARDRAILS.md`) |
| `library/agents/`, `library/skills/` | Summaries of related agents and skills, each with what AEGIS takes and leaves |
| `dropbox-inventory.md` | Notes from the Dropbox search, including session history and access limits |

Run the checks:

```
cd aegis
python3 -m unittest discover -s tests
python3 tools/spec_lint.py AEGIS.md
python3 tools/render_guardrails.py --check
```
