# Harness probe protocol

Depth for `agent-harness-engineering`. Load when writing the compiler's gate, the
probe record, or the compose decision.

## The eight components (Harness² taxonomy)

| # | Component | What belongs in it | Edit rule |
|---|---|---|---|
| 1 | System prompt | voice, identity, project rules | editable; may not contradict law |
| 2 | Guardrails | laws, security policy, refusal rules | **read-only input** |
| 3 | Memory | provider, db path, recall budget, write policy | wiring only, never contents |
| 4 | Tool guidance | tool descriptions, effort level, result budget, allowlist | editable; highest yield |
| 5 | Subagents | agent cards, routing, delegation limits | editable |
| 6 | Skills | procedural memory (`SKILL.md` trees) | editable; never silently rewrite a skill a run depends on |
| 7 | Scripts | deterministic stations, one correct sequence | editable |
| 8 | Plugins | hooks around every tool call | additive only — a plugin edit is a trust edit |

## Invariants, and the failure each prevents

| # | Invariant | Prevents |
|---|---|---|
| I1 | model frozen + pinned | un-attributable comparisons |
| I2 | every component present and inside the estate | a manifest citing a path another machine lacks |
| I3 | no live db / cache tree inside a sync root | the estate's own clog, rebuilt by design |
| I4 | no literal secrets (references only) | a key committed into a synced folder |
| I5 | skills resolve to real `SKILL.md` | a harness that loads 90 skills and can run 60 |
| I6 | every declared surface implemented by a target | claiming parity the runtime does not have |
| I7 | probe set + scorer declared | "improvement" with nothing to measure against |

I3 needs care with strings, not just paths: scan every path-shaped value under every
component — a `memory.db_path` is the single most likely place to reintroduce a live
database. A directory called `... Memory SQLite+Vec DB` is legitimate owned state; a
file ending `.db`, `.sqlite`, `-wal` or `-shm` inside the sync root is the violation,
and so is any path segment matching a cache dir name (`node_modules`, `.venv`, `.git`).

## Minimal gate (shape, not a library)

```python
def check(m):
    out = []
    def add(code, ok, detail): out.append((code, bool(ok), detail))
    mv = m["harness"]["model"]
    add("I1", mv.get("freeze") is True and mv.get("id") and mv.get("provider"),
        f"freeze={mv.get('freeze')} id={mv.get('id')}")
    # I2 walk every component dict for file/path keys; require exists() and inbound
    # I3 walk every path-shaped string; fail on live-db suffix or cache segment under the sync root
    # I4 regex the manifest blob AND every component file for key-shaped tokens
    # I5 count SKILL.md under the skills component; zero fails
    # I6 intersect declared surfaces with each target's supported set
    # I7 require probe.tasks and probe.scorer
    return out, all(ok for _, ok, _ in out)
```

Print one line per invariant with PASS/FAIL and the detail, then exit 1 on any
failure. The detail string is what makes the gate useful six weeks later.

## Probe record

```json
{
  "harness_digest": "<sha256 of the component set>",
  "model": {"id": "...", "provider": "..."},
  "changed_component": "tool_guidance",
  "synthetic": false,
  "tasks": [{"id": "status-answer", "pass": true, "tokens": 812, "seconds": 14.2}]
}
```

- `synthetic: true` on fixtures only; every consumer must print that warning.
- `changed_component` is what makes a win reusable — without it the compose step can
  only say "B is better", which does not transfer to the next model or task.

## Compose decision table

| Δpass | Guardrail | Cost | Decision |
|---|---|---|---|
| > 0 | intact | inside budget | keep; record the lesson with digest + delta |
| > 0 | intact | over budget | keep only if the owner accepts the trade; record as a loss otherwise |
| > 0 | regressed | any | reject — a win bought with a rule is not a win |
| > 0 but unattributable | any | any | re-probe with exactly one component changed |
| 0 | any | any | keep the smaller harness; spend the next probe elsewhere |
| < 0 | any | any | revert; append to the rejected-edits list |

Model ids differing between the two records: refuse, exit non-zero, explain that the
comparison would measure the model rather than the harness.

## Improvement harness format

One dated line per lesson, in a file a human reads:

```
2026-10-20 | tool_guidance | 1eaf0ede → 9c31ab22 | +12.0 pts | -4% tokens | name the failed document in a correction answer | skills/comms-recipes
```

Rejected edits live in the same file with the reason. A lesson that cannot name its
component, its delta, or its home is an opinion and does not go in.
