# Self-account probes — capabilities, instincts, learned knowledge

Use when asked what MITRA has built, what it has learned, or how it improved over a window. Three
separate axes. Store row counts answer only the third; an answer built from them alone is a defect list.

Everything here is read-only.

## 1. Capabilities — what the code can now do

```bash
ls plugins/mitra/*.py            # each module's docstring states its contract; wc -l for size
find "$HERMES_HOME/skills" -name SKILL.md | wc -l
for d in "$HERMES_HOME/skills"/*/; do echo "$(basename $d) $(find "$d" -name SKILL.md | wc -l)"; done
grep -n "register_tool" plugins/mitra/plugin.py      # tools the plugin adds
grep -n '"name":'        plugins/mitra/memory.py      # provider tool schemas
```

**mtime is not newness.** Terraform rewrites every capability skill on plugin load with identical
content, so `find -newermt <window>` counts regenerated files as new capability. Classify by frontmatter
instead:

| `metadata.mitra.source` | `kind` | origin |
|---|---|---|
| `capability-registry` | `capability` | generated from the corpus capability registry |
| `evolution` | `evolved` | written by `evolution.py` from observed turns |
| absent / hand-added | — | authored, the only kind that represents new human work |

## 2. Instincts — procedural memory outside the brain

Tree: `~/Dropbox/MITRA Memory/instincts/{personal,inherited,evolved}` plus `README.md`, `identity.json`,
`observations.jsonl`.

- Count instinct **entries**, not files — each YAML holds several:
  `len(re.findall(r"^id:\s*\S", text, re.M))` (and the same for `^trigger:`). File count understates by
  three to seven times.
- Group by origin: `personal` (own experience), `inherited` (imported from another agent/export),
  `evolved` (written by the loop). `evolved/skills/*.md` and `evolved/commands/*.md` are loop output.
- An instinct file that fails to parse loads as nothing, and nothing reports it. Parse every file with a
  strict YAML parser over the frontmatter block before counting, and report "N entries in M files, K that
  parse" rather than a bare count. The usual killer is a Windows path inside a double-quoted scalar
  (`evidence: "C:\Users\..."`) — `\U` is not a legal YAML escape, so the whole file is rejected. Convert
  the value to a single-quoted scalar (keeping the path) rather than deleting the evidence.
- When writing an instinct, the file is frontmatter plus a prose body. A validator that treats the whole
  file as YAML rejects the body and saves nothing, so write it with a plain text write and then parse only
  the frontmatter to verify. A silently skipped instinct looks exactly like one that was never written.
- `observations.jsonl` at 0 bytes with a stale mtime means the instinct stream is **dead**. The
  `personal/` and `inherited/` files are imported snapshots, not live learning. Say exactly that rather
  than "it has 74 instincts and is learning".

## 3. Knowledge — what was actually learned

```bash
grep -c '^§$' "$HERMES_HOME/memories/MEMORY.md"      # curated entries
wc -c         "$HERMES_HOME/memories/MEMORY.md"      # against the live memory_char_limit
```

Constitution — rule ids with their evidence tiers, from the codex skill:

```bash
grep -oE "(CMP|DEL|STD)-[0-9]{3}[^)]*\((E[0-9])" "$HERMES_HOME/skills/mitra/codex-codex/SKILL.md" \
  | sed 's/.*(//' | sort | uniq -c
```

Report E1 (owner-ruled) separately from E2 (inferred) and E4 (proposed) — the tier is what decides how
much the rule is worth quoting back at the owner.

Graph weight, by node:

```sql
select name, type, mentions from entities order by mentions desc limit 8;
```

`core/decisions.db` — sample before quoting any count. Rows like
`salience skip {"alt": null, "score": -0.16}` are telemetry, not decisions; if they dominate, report the
shard as polluted instead of counting them as reasoning.

## 4. Evolution journal — is the loop actually observing?

```bash
wc -l "$HERMES_HOME/mitra-evolution.jsonl" && ls -la "$HERMES_HOME/mitra-evolution.jsonl"
```

- Two or three lines whose `session` is `s1`/`s2` are a seeded test, and any skill derived from them is a
  demo of the mechanism, not something learned from real work.
- An mtime equal to the creation time means nothing has been recorded since it was written.
- Claim the loop learns only when the line count grows across real sessions.

## 5. Context-injection audits — "dump what you were given, what you dropped, what you cannot reach"

External reviewers probe the memory layer with protocols (verbatim dump, drop log, negative space,
reconstruct-then-search, isolation, injection). Answer from measurement, not introspection.

1. **Inventory the context by component.** Name each one and where it sits:
   - MEMORY.md and USER.md: system prompt; measure with `wc -c`
   - identity and rules text, skills index, tool schemas: system prompt
   - recall block: appended to the user message inside `<memory-context>`
   - history
   Mark every size you did not meter as (I). There is no token meter, so the total is UNKNOWN plus an estimate.
2. **Verbatim dump = mechanical reproduction.** The recall block reaches the model as context, not as a file,
   and retyping ~75k chars is reconstruction. Run `scripts/reproduce_recall.py` with the exact message text.
   Prove fidelity by matching its first items against the block actually received. Save the reproduced block
   beside the report, and quote only the head and tail of the live block verbatim.
3. **Drop log.** Nothing logs drops and nothing persists the injected block. Session rows hold User/Assistant
   text only, so past budgets cannot be audited. List the omission mechanisms in pipeline order from
   `memory.py` `_search`/`_format`:
   - table scope
   - registry scope
   - superseded filter
   - similarity floor
   - candidate cap
   - character budget
   - item truncation
   - class weights
   Count only what the reproduction counts (the dropped-by-budget figure).
4. **Negative space** = unregistered shards (diff `index.db` against the `.db` files on disk), archived stores,
   the never-prefetched tables (sessions, chunks, graph), and devices you cannot reach.
5. **Reconstruct-then-search on a subject.** Write beliefs from the always-injected tier only, then search
   (memory_search, the primary artefact, negative greps for the disputed figure) and tabulate the deltas with
   row ids. Check where each surviving claim comes from. Session rows with `class=None`, `ref=None` are the
   assistant's own earlier replies, so a subject known only through them has a self-referential evidence
   chain. Say so, and hunt the primary source (mail, meeting note, commercial sheet) before trusting the figure.
6. **State protocol deviations first:** a non-fresh session, turns merged into one reply, a skipped
   acknowledgement. A contaminated run reported as clean is the failure the audit exists to catch.
7. **Predict the later probes from the code**, then let the run confirm or falsify them:
   - no prediction store → "surprise" probes fail
   - no calibration history → calibration probes fail
   - no client filter in prefetch → isolation probes fail
   - the recall wrapper's framing → injection exposure
   Write the result to a file the user pastes, with tags (L)/(S)/(I)/(U) and real row ids or NO POINTER.

## 6. Answer shape

Verdict → capabilities (modules and skills, with counts) → instincts (counts by origin, and whether the
stream is live) → knowledge (rules by evidence tier, curated entries, graph size, precision ratios) →
what was *not* learned → smallest next fix, one question at the end.

Two hard separations:

1. Machinery built is not knowledge gained. Name which of the three axes actually moved.
2. Volume is not precision. Tens of thousands of rows with no subjects and no vectors is an ingested
   keyword index; the ratio, not the total, is the honest number.
