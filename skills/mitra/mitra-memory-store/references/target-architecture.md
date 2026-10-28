# Target memory architecture: structure, evolution, devices

The owner-approved spec is `Dropbox\1. All Important Docs\2. Notes and Knowledge\Infrastructure Diagnostics\Brain Spec\BRAIN-ARCHITECTURE.md`. Its status is **core frozen, contract open**:

- Frozen core: the four places, the event and the five rules.
- Open contract: Part S (survivability) and Part M (elevation and mathematics). These change only on a measured result.

Read the spec before proposing any brain change. This file is the condensed version, plus the rules for keeping it coherent. Do not migrate anything until he says go.

## Principle

Keep what MITRA has read (the library) separate from what MITRA has concluded (knowledge). Knowledge is small, typed and earned. The library is large and is searched only on demand.

Mixing the two is the root cause of noisy recall. Bulk ingest writes document fragments into `core/memories` as `atomic`/`e4`, and prefetch injects them on every turn. Measured: only 56 of ~69.6k core rows are `scope=user`; the rest are `scope=corpus`.

## Four places, no fifth

1. **LOG.** The only thing ever written.
   - Append-only events, one file per device per day (`brain-log/<device>/<date>.jsonl`), hash-chained with `prev_hash`.
   - Never injected into context.
2. **STRUCTURED KNOWLEDGE.** Local SQLite derived from the LOG, rebuilt by replay, never synced.
   - Day-one types: fact, decision (with reason, trade-off, decider and revisit trigger), person, procedure.
   - `principle` is activated later, gated by its track record.
   - Lens is an optional field.
3. **WORK.** One record per engagement.
   - Holds status, commitments, owners, dates, numbers marked confirmed or unconfirmed, open questions, next action, and the event history.
   - A turn reads the card (≤1,500 chars), never the whole record.
4. **LIBRARY.** Transcripts, decks, chunks, the reclassified fragments.
   - Searched with citations, never prefetched.
   - It is rendered as quoted data, never in the system role.
   - A library hit becomes knowledge only by promotion, with its source attached.

The profile (MEMORY.md/USER.md), the mirror and the graph index are views of these four, not extra places.

- The profile becomes a generated view of the E1 facts and decisions within a character budget.
- Environment notes must become facts *before* the swap, or they are lost.

## The event

Every event carries:

- identity and chain: `id` (content hash), `prev_hash`, `seq`, `L` (Lamport counter), `device`
- who and when: `wall_time` (display only), `author` (`person:` / `assistant:<model>` / `ingest:` / `system`)
- what: `kind`, `subject`, `scope` (personal or `client:<id>`), `type`
- trust: `authority`, `evidence` tier
- provenance: `source` = `{path, content_sha256, locator, span, captured_at}`
- lifecycle: `replaces`, `valid_from`/`valid_to`, `modality`, `payload`, `code_ver`

An event keeps its author, device, source and tier forever. Sync and merge never reinterpret one: an assistant's E4 note from another device must never arrive as the owner's E1.

## Authority is not evidence

There are two dimensions, not one tier:

- **authority** (`owner` / `delegated:<name>` / `none`) decides what MITRA should *do*. An owner rule beats any document.
- **evidence** (E1 primary record … E4 inferred or assistant-said) decides what is *true*.

If an owner statement of fact conflicts with newer, independent primary evidence, it becomes a CONFLICT for the owner. Neither side wins automatically.

## Rules enforced in code

1. No source and no tier: the write is refused and logged as a scar.
2. Supersede closes the old item and points to it. A supersede that cannot be applied refuses the write.
3. Assistant statements are E4, labelled "assistant said", and rank below E1/E2/E3.
   - Repetition never promotes them.
   - Only an independent source does, as a new E2.
4. Recall can return nothing, and the turn says so.
5. Every injected item shows its id and tier; every dropped item is logged with its reason. The log goes to the local diag store, never the replicated LOG.
6. Client wall, enforced *below* retrieval:
   - The harness sets the scope, never the model.
   - Each client gets its own shard file.
   - Read, search, fetch, cache, export and write references are all scope-bound.
7. Conflicts are decided by the brain, never by the sync layer.
8. Every core row has exactly one disposition: `active_knowledge`, `consolidated`, `library_reference`, `unresolved_conflict`, `pending_review` or `rejected`. No row stays retrievable just because it was ingested.

## Turn: two paths

**Read path (before the answer):**

1. Apply new log lines from other devices.
2. Set the scope.
3. Read the WORK card.
4. Fetch the FACTS the card points to: FTS5 first, vectors only on the shortlist, scored RRF × evidence weight × authority weight × recency.
5. Apply the relevance floor.
6. Surface conflicts.
7. Fill the character budget: a greedy knapsack by score per char, ties broken by id.
8. Render per model under "background, verify before use".

The LIBRARY is searched only on request. Targets: a 2–3k-token situation model; ≤300 ms warm, ≤2 s cold.

**Write path (after the answer, in `sync_turn` / `on_turn_complete`):**

- Write the retrieval diagnostics locally.
- Capture candidates within a per-turn character budget.
- Dedupe by hash.
- Record predictions and link outcomes in WORK.
- If no non-metered model is available, store the raw turn as "extraction pending". That queue has a size budget, and a scar is raised when it overflows.

## Data → wisdom ladder

The rungs:

1. Data: the LIBRARY.
2. Information: capture events with a locator.
3. Knowledge: sourced, tiered claims.
4. Experience: prediction vs outcome, stored in WORK, later as episodes.
5. Wisdom: a principle carrying scope, exceptions, an n/N track record and calibrated confidence.

How a principle is earned and lost:

- **Promotion:** the 5th percentile of its Beta posterior track record must sit above the base rate, and the owner must approve.
- **Demotion:** when its calibration gap exceeds 0.10.
- Without recorded outcomes nothing reaches wisdom; the system only gets more confident.

## Elevation of atomic memories

1. Disposition first, deterministically and with no model. Table-row fragments and sub-120-char corpus rows go to `library_reference`. The move is journaled and reversible.
2. Then cluster only prose candidates (~11.8k rows).
3. Synthesize at temperature 0, with every sentence citing member ids.
4. Verify by entailment against the cited span.
5. Formalise where a test fits.
6. Accept a batch only if QR ≥ 0.98, critical-fact loss = 0, traceability = 1 and isolation violations = 0.
7. Promote: members become `consolidated` (kept as evidence, never deleted).

Elevation targets are forms inside existing types, not new stores:

- `person/characteristic`
- `procedure/heuristic`, `thought_process`, `competence`
- `principle/mental_model`, `rule`

A competence is `verified` only after its contract's tests pass in a clean environment. Equations live in the existing Models registry (`modelctl validate`), not a new one.

## Learning loop (triggered by use, never by a scheduler)

- **Per turn:** capture and conflict detection only, no promotion.
- **Nightly:** runs at the first session after a day boundary, and only on a non-metered model. It proposes candidates and promotes nothing. Elevation slices run here too.
- **Weekly:** a ~10-minute owner review. Rejected candidates are kept as negative examples.
- **Quarterly:** an architecture change, with replay and a written rollback.

The loop may not propose changes to itself until the probe set has ≥100 items.

## Sync, devices and survivability: no hub, no cron

- **One writer per file**, not one writer per system. Each device appends only to its own log. Dropbox carries the files, so a single device dying loses only its unsynced seconds.
- **Append protocol:** O_APPEND, then fsync before the write is acknowledged. A torn last line goes to `<file>.torn`. The first append of a new day seals yesterday's file with `{count, last_hash}`.
- **Out-of-Dropbox mirror:** every device keeps an append-only copy of every log at `C:\MITRA\brain\log-mirror\`, plus `MANIFEST.jsonl`. A synchronized deletion cannot reach it.
- **Replay:** sort by `(L, device, seq)`, and state is a pure function of the event set. Order-independence is a release test (100 shuffles, one state hash). A missing or truncated segment stops replay and raises a scar.
- **Apply on use, not on a timer:** new lines are applied when a turn starts, by comparing file sizes against stored offsets. When MITRA is not running, nothing needs to sync.
- **Android:** the Dropbox app does not keep folders synced in the background. Use the Dropbox API in-process: a `list_folder/continue` cursor at turn start, and upload at write time.
- **Proof of agreement:** a convergence hash (log position → hash of the derived store), checked by fleet doctor.
- **Snapshots:** taken at session end *or* at any turn that finds the last one more than 24 h old. Fleet doctor fails past 48 h.
- **Cold store:** uses a credential with no delete right.
- **Old jobs:** no existing backup job retires until the clean-machine rebuild test passes.
- **Protected roots:** log, mirror, snapshots, LAW, Anirudh Model and Meeting Intelligence are refused by realpath to delete, move or overwrite tools.
- **Loss and recovery limits:** state RPO/RTO per scenario. Never write "nothing is lost".

## Conflict rules

- Identical content: idempotent.
- Action questions: authority wins.
- Truth questions: the higher evidence tier wins, with a pointer to what it replaced.
- Owner fact vs newer primary evidence: CONFLICT, which goes to the owner.
- Same-tier, different content: CONFLICT, which becomes a question to the owner.
- E4 vs E4: keep both at low confidence, and inject neither as an assertion.
- Two devices replacing the same event (same `replaces` id) is how concurrency is detected. Lamport ordering makes the result deterministic.

## Migrating the current store

- Run release-gate tests on a disposable replica, never the live tree.
- Reclassify bulk-ingest rows into the LIBRARY via dispositions, with a journal. Delete nothing.
- Mount the archived chunk, graph and enterprise shards and register them. Re-measure counts before citing them.
- Seed WORK from the canonical Meeting Intelligence archive. Access it read-only; `mtg.py` stays its only writer.

## Owner rulings already made (do not re-ask)

- **Deletion, erasure and bulk actions (invariant 21).** Small standard edits (grammar, templates, formatting) are allowed and logged. Anything else needs his approval first: multi-item or non-reversible deletes, moves or overwrites; true erasure; and changes to decisions, client or person records, source documents and owner-stated rules.
  - Stage-2 dispositions and dedupe count as bulk actions. They are never automatic.
  - Procedure: itemised plan with counts → his approval → execute exactly that plan → item-by-item reconciliation.
- **RPO/RTO accepted:**
  - All devices lost: 24 h of data, 4 h to recover.
  - Single device lost: 1 h to recover.
  - Revise only on a failed drill, and show the measured result.
- **No local model (Ollama) for now.**
  - Reason: output from an unattended model propagates to every device as a rule.
  - Elevation stages 4–6 (synthesis, verification, formalisation) run only in a session he is in, on that session's model.
  - Their output is `pending_review`, never an active rule.

## Choices still his

1. **The probe set.** MITRA drafts it; only he confirms the answers. Thresholds are calibrated on a separate calibration set, never on the probes.
2. **The cold-snapshot target.** Example: a B2/R2 bucket under a no-delete key.
3. **Additions to the frozen core.** New knowledge types and new event fields, e.g. the pending proposals in the next section.

## Approved by the architect review (2026-10-21) as v1.2, Part V of the spec. Core-changing items await owner confirmation.

His INTERNALIZE protocol, the "Holistic Mind" layers, the Cognitive-OS review and Memory Engine 2.0 each asked for capabilities that v1.1 lacked. Spec Part V adds:

- **`relation` type:** two entities, a typed edge (`decided_by`, `depends_on`, `blocks`, `supersedes`, ...), validity dates, source and tier. The graph tables are derived from these, and recall gains a traversal route.
- **`procedure/lesson` form:** origin, hypothesis, test, promotion state, outcome. This is the improvement ledger.
- **One source register for the LIBRARY,** merged with the organiser's `_REGISTRY/ledger.db`, plus a `sensitivity` field on events. Personal-sensitive items keep metadata only.
- **As-of queries** (state at T, diff between T1 and T2) over `valid_from`/`valid_to`.
- **Replay against past episodes** before a candidate reaches review.
- **Smaller fields and naming:** an `observed_at` field separate from `valid_from`, a contradicting-evidence list, and one lifecycle vocabulary.

Two correct defaults for legacy rows:
- Bulk-ingest rows get `lifecycle_stage=parsed` and `sensitivity=unclassified`, never `internalized`.
- Owner rules get `authority=owner` only through an itemised plan that he approves.

The INTERNALIZE skill and its estate copy were corrected on 2026-10-21:
- invariant 1 now says the log in Dropbox is authoritative, local stores are derived, and recovery copies outside Dropbox are allowed;
- §5 now says one writer per file, with no writer service.

Re-check both before running /internalize.

## Part K: knowledge-first (owner-approved)

Rule: pointers may route, only content may know.
- **Invariant 22:** every fact, decision, person, procedure and WORK card is usable with its source hidden. Text that is only a path, an id or a fragment is refused into knowledge and goes to the LIBRARY.
- **Invariant 23:** `resolve()` returns content or UNRESOLVED (with a reason), within 3 hops and a fan-out of at most 8. On a miss, the fallback is a quoted, labelled LIBRARY passage. LIBRARY chunks count as content: they may be quoted, never presented as settled.
- **Distillation without a model:**
  - Meeting Intelligence schema fields → E2 facts.
  - Anirudh Model decisions and patterns → decision and person records.
  - The curated notes → facts.
  - The first run of each extraction is a bulk write that needs approval. Only generalisations wait for review.
- **Metrics, computed at session start:**
  - pointer-to-content ratio ≤ 0.25
  - grounding ≥ 0.90
  - unresolved rate, kept visible
  - router-off delta
- **Gate tests 11–13:** router off, a pointer cycle, and a 50-item hidden-source sample.

Adopt from the categorisation addendum, if the owner confirms: category cards as written summaries (MITRA proposes, he approves), a deterministic storage filter, `causes` downgraded to `correlates-with` when no outcome supports it, UNRESOLVED reason codes plus a known-unknowns list, and categories growing more slowly than items. The rethink of every memory surface is in `Brain Spec\MEMORY-FILES-RETHINK.md`.

State a recommendation, and invite pushback.
