# SPEC-DEEP v2 — from capability note to implementable specification

Mode B of `repo-capability-docs`. Mode A answers *what the system is and how it works*. Mode B answers *build it,
behaviourally, with no source access and no network — and know when your build is wrong*. One file, thirteen
sections, four labels, eleven gates.

Trigger phrases: "specification", "implement from this", "build it without the repo", "deepest self-sufficient
document", "no access to the source", "callable surface", "state machines".

## Source-access branch — decide first, record at the top

State exactly one in §0:

- **A** `Source available: <path or archive>, <sha256>.` → extract aggressively; `READ` claims are permitted.
- **B** `Source not available.` → every inherited claim becomes `UNKNOWN`-with-probe unless independently confirmable;
  the document is a re-implementation brief and §0 says so in its first paragraph.

A document that reads like A but is B is the failure this protocol exists to prevent. Never blur the branch.

## Evidence model — four labels, no fifth

| Label | Meaning | Obligation |
|---|---|---|
| `READ` | read directly from source or a generated artefact | anchor (path:line, schema row, config key); state the fact in full |
| `RAN` | executed | the exact command and the observed output |
| `INFERRED` | reconstructed from signatures, call sites, naming, contracts | the inference **and** its basis; name the weakest link |
| `UNKNOWN` | not determinable | exactly one probe (command, test, query, measurement) that settles it |

The baseline executed nothing, so inherited behaviour is `READ` at best. Anything whose truth depends on runtime — a
timeout firing, a heartbeat arriving, a race ordering, a retry triggering, a reaper acting, a backoff shape — is
`UNKNOWN` until run. Never promote `READ` to `RAN`.

## Self-sufficiency rules

- **R1** No pointer stands in for content. Readable schema, migration, config, test or signature → write its substance.
- **R2** No external URL is load-bearing. No-network readers must be able to implement every mechanism.
- **R3** Replace "the code does X" with "X, with these inputs, produces these outputs, raises these errors, leaves this state".
- **R4** A flagged contradiction is resolved as far as evidence allows; if not, both readings plus the discriminating probe.
- **R5** Every parameter value preserved exactly — no rounding, no dropped units.
- **R6** A policy choice (prompt string, CSS class, message copy) is described by its constraints, never invented verbatim.
- **R7** Every closed set enumerated. No "etc.", "such as", "and others".
- **R8** Stands alone: no source, no network, no memory of the repository, and no guessed field name, type, default,
  transition, error condition or limit.

## The thirteen sections

| § | Content |
|---|---|
| 0 | Orientation: access branch, scope, evidence legend, what this document can and cannot enable, and the capability-coverage table (one row per capability, level BUILDABLE / CONTRACT / ABSENT) |
| 1 | Architecture: component inventory, process model, load-time vs call-time, data-flow with every box expanded (inputs, outputs, failure), module call graph |
| 2 | Callable surface and module contracts (§F) |
| 3 | Data model and entity graph: entities, fields, relationships, invariants; cross-module structures |
| 4 | State machines and lifecycles: every long-lived object |
| 5 | Capabilities: one section per mechanism, each to the depth ladder |
| 6 | Contracts: event schema, agent YAML, HTTP surface, auth, environment, error model, side effects, dependency contract |
| 7 | Bootstrap and operations: bare host → first turn; install, run, migrate, test, observe, upgrade, uninstall, platform limits |
| 8 | Verification and test corpus: runnable cases + a regeneration acceptance harness |
| 9 | Evidence: re-verified claim ledger, drift report against the baseline, resolved contradictions, census reconciliation, UNKNOWN table |
| 10 | Reproduce: numbered rebuild steps with done-checks, minimum viable mechanism, ablation plan, failure boundary |
| 11 | Completeness matrix: every inventory area, one status, one section reference |
| 12 | Regeneration dry-run and blind-implementer gap report |

## §F — the function layer (mandatory)

**Callable table** — one row per load-bearing callable:

| Column | Content |
|---|---|
| Callable | fully-qualified name |
| Kind | function / method / class / constructor / entry point |
| Signature | parameter names, types, defaults, return type, raised exceptions |
| Contract | preconditions, postconditions, invariants, side effects |
| Dependencies | which other callables it invokes, by contract not body |
| Failure behaviour | what it raises or returns per error condition |
| Concurrency | safe concurrently? what does it synchronise on? |
| Evidence | READ+anchor, INFERRED+basis, or UNKNOWN+probe |

**Data structures** — every structure crossing a module boundary as a field table (name, type, optionality, default,
validation rule, meaning): event/delta types, AgentSpec/AgentDef, ExecutorEvent subtypes, policy verdict and phase
types, session item types, tunnel frame types.

**State machines** — per long-lived object: states (enumerated), events, transitions (from → event → guard → to →
side effect), terminal states. Required: turn lifecycle, harness process, approval (ASK), runner/host reconnect,
migration.

**Algorithm pseudocode** — turn execution and event translation; policy evaluation (ordering, short-circuit, payload
rewrite, exception handling, fail-closed/fail-open); event-batch validation and persistence; SSE fan-out; harness
spawn/reap; migration upgrade/refusal; agent-YAML detection and translation. Every state, guard and error branch named.

**Configuration resolution** — precedence chain per surface (env vs config file vs project-local vs CLI flag vs
default), winner rule, malformed-value failure.

**Dependency contract** — hard runtime, optional, dev-only; why each exists; what a re-implementation must provide or
substitute; the pinned ranges.

**Public vs internal** — supported extension points (registries, entry-point groups, hooks) with registration
mechanism and validation rule; and the internals that are explicitly not a contract.

## Depth ladder — every mechanism

| Level | Content |
|---|---|
| L1 CONTRACT | what it does, why, boundary |
| L2 SCHEMA | every field, type, requiredness, default, validation rule, exact error |
| L3 ALGORITHM | state machine or step sequence, ordering, concurrency, transition side effects; pseudocode where prose is ambiguous |
| L4 WIRE | exact message/frame/request/response shapes, field names, encodings, size limits, ordering, terminators, heartbeat/idle semantics |
| L5 ACCEPTANCE | executable tests: input, action, expected output, expected side effects, expected error, exact state after |
| L6 EDGE CASES | boundary values, empty/oversized/malformed input, cancellation, timeout, disconnect, retry, partial failure, resulting state |

Specified = L5. L6 mandatory for anything under FAILS WHEN or DEGRADES WHEN.

## UI depth variant

For `web/`, `editors/`, `integrations/slack/` and the mobile/desktop shells, L5 means **component contract**: component
tree with props, state and event contracts; rendering boundary (SSR/CSR), history-fallback rule, base-path handling;
the SSE parser grammar and unknown-frame behaviour; the identity probe and its timeout/fallback. Per-hook and
per-component bodies are OUT-OF-SCOPE and recorded as CONTRACT-ONLY with the reason and the fidelity consequence.

## Areas that must be enumerated

1. **Event schema** — every event/delta type with fields, types, optionality, terminal status; ordering guarantees;
   heartbeat cadence and wire shape; the turn-ended rule; the internal-event → wire-delta table; client behaviour on
   an unknown type.
2. **Agent YAML** — schema table for both shapes; detection algorithm in order with exact rejections; a valid and an
   invalid example per rule; exact error text or machine code per failure.
3. **HTTP surface** — every path and operation: method, auth, request schema, response schema, status codes, error
   body, pagination/limits, idempotency, rate limit; undocumented operations named with the reason.
4. **Auth** — every mechanism: header/cookie names, precedence, failure behaviour, token lifetimes, trust boundary,
   exempt paths and why.
5. **Environment** — one row per key: name, type, default, where read, effect, malformed-value failure, owned vs
   inherited. Reconcile the total against the baseline's count.
6. **Error model** — condition → error class/code → written or not → what the caller sees → retryable. Include the
   synthesised-DENY, abstain, declined-ASK, batch-limit, newer-build refusal and tunnel-auth cases.
7. **Persistence** — DDL equivalent per table; migration semantics; per-engine behaviour; size rules; UUID encoding;
   retry policy.
8. **Policy engine** — evaluation algorithm, verdict schema, ASK lifecycle, CEL subset with exact builtins, registry
   allowlist, one acceptance test per verdict.
9. **Harness contract** — interface, process lifecycle, concurrency rule, event contract, TUI bridge protocol, every
   registered harness with its resolution path and parameters.
10. **Sandboxing** — per backend: mechanism, mount/allowlist, network policy, privilege sequence, absent-backend
    failure; credential proxy protocol and the proof that the agent never holds secrets.
11. **Tunnels** — handshake, auth, token lifecycle, framing, reconnect/backoff, token-mismatch behaviour, which side dials.
12. **Clients** — state machines, hand-written parsers with grammar, unknown-frame behaviour, whether parity is tested
    or assumed.
13. **Test corpus** — fixture, action, assertion, expected failure message per case, plus the regeneration acceptance
    harness.

## Work queue — in this order

**Q1** The baseline's contradictions, each with a verdict: RESOLVED-CODE-WINS / RESOLVED-DOC-WINS /
UNRESOLVED-WITH-PROBE. No restatement.
**Q2** The baseline's not-read list, by descending proximity to the irreducible four: (a) the irreducible mechanisms;
(b) every claim in the baseline ledger, re-verified; (c) the newest ten migrations; (d) the executor interfaces;
(e) built-in tools, name + input schema + side effect; (f) server routes and auth; (g) the rest.
**Q3** Census reconciliation with deltas against the baseline.
**Q4** The full environment table, reconciled.
**Q5** The claim ledger: claim, verdict, corrected value, anchor.

## Drift report

Every point where the document disagrees with the baseline: baseline claim | baseline anchor | finding | evidence |
verdict. Disagreements are the highest-value output; agreement is assumed and is not reported.

## Completeness matrix

Every inventory area with exactly one status: SPECIFIED (with section) / CONTRACT-ONLY (with the reason it is
sufficient and the fidelity consequence) / UNKNOWN (with probe) / OUT-OF-SCOPE (with criterion and consequence).
100% of entries; an unlisted area is a defect.

## Regeneration dry-run

Blind-implement the four irreducible mechanisms from the document alone. Record every stop where a guess was needed.
Done means zero guesses at: a field name, type or default; a state transition or its ordering; an error condition or
its resulting state; a size limit, timeout or retry count. Report the gap count per mechanism; any survivor goes into
the UNKNOWN table with a probe.

## Gates — eleven, reported verbatim

| Gate | Check |
|---|---|
| G1 | structure: 13 sections present |
| G2 | depth: every mechanism subsection reaches L5; L6 where a failure was claimed; every mechanism carries an id (C1, C2 …) and each id group runs 1..n with no gap, so a deleted mechanism cannot hide behind a smaller count |
| G3 | enumeration: no "etc.", "such as", "and others" |
| G4 | self-sufficiency: no load-bearing URL; no pointer-as-payload |
| G5 | evidence: no READ/RAN without an anchor, no UNKNOWN without a probe |
| G6 | matrix: 100% inventory coverage, every row a legal status |
| G7 | callable surface: callable tables, data-structure field tables, state machines all present |
| G8 | environment: the full table present and reconciled against the baseline count |
| G9 | drift: drift report present, every entry carries a verdict |
| G10 | blind-run: unresolved-guess count 0 for the irreducible mechanisms, and stated |
| G11 | discrimination: a recorded deletion test that removed a mechanism and broke the document — run it for real: delete one mechanism on a copy, re-gate, record the gate's own output. A gate that still passes after a mechanism is deleted has a blind spot; fix the gate before claiming the test |

A gate that cannot fail proves nothing: run each against a mutated copy and record the failure.

## Anti-patterns — automatic failure

"See <file>" as the specification · a component named without inputs, outputs and failures · a list introduced with
"including"/"such as"/"etc." where a closed set exists · a schema in prose instead of a field table · a state machine
in prose instead of transitions · an acceptance test that says "verify it works" · any fabricated constant, field
name, signature or error string presented as READ · a wire event name, status code, credential header, phase set or
default chosen because it is plausible rather than read from the module that defines it · a completeness claim the
matrix does not support · a dry-run that passes because the document was consulted during the dry-run.

## Extraction discipline — before any prose

A mode-B document is read as authoritative, so an invented string is worse than a declared `UNKNOWN`: the builder
implements it faithfully and fails two mechanisms away from the error.

- **One deep extraction per mechanism group, before drafting.** Each returns anchored facts plus its NOT-READ list.
  Run the extraction first; a draft written from a shallow pass reads well and is checked only against itself.
- **Every table comes from a script over the tree** — env keys, DDL, event classes, callables, route groups — quoting
the source line, so the table can be regenerated when the source moves.
- **Strings, codes, headers, phases, enum members and defaults are read, never named.** If the defining module cannot
  be found, the row is `UNKNOWN` with the probe, not a plausible value.
- **Count the way the code reads.** Environment keys must include helper-read literals and constant-indirected reads
  (`environ.get(CONST)`); a literal-only sweep undercounts by roughly a third on a real product tree.
- **Table completeness is stated as a fraction.** Fewer rows than the claimed count is disclosed with the reason.
- **Assemble, do not hand-write, a long document.** Keep one file per numbered section plus one file of generated
tables, and join them with a small assembler that substitutes named placeholders: tables then regenerate when the
source moves, a single section can be rewritten without touching the other twelve, and a correction replaces a
marked block instead of retyping a 2,000-line file. Never hand-edit a generated table; regenerate it.

## Process

0. Extract: fan out the per-mechanism deep readers, generate the tables, and settle every string and constant before
   writing a sentence of prose.
1. Source-access branch; re-verify the baseline; relabel.
2. Enumerate: every group a list, every summary a table.
3. Callable surface and module contracts.
4. Data model, state machines, pseudocode, configuration resolution, dependency contract.
5. Depth ladder, mechanism by mechanism.
6. Self-sufficiency sweep (R1–R8); drift report.
7. Completeness matrix; blind-implementer dry-run and gap closure.
8. Gates and final report, with a changelog of what each pass changed.

Stop only when the gates pass, or when every surviving gap is UNKNOWN with a probe.

## Definition of done

A reader with the document, no source and no network can stand up the server; define and run a declarative agent;
register a harness behind the single contract; exercise the policy choke point with all three verdicts; run the
tunnel model with a host behind NAT; execute the regression corpus — and can tell when their implementation is wrong.
The matrix, all eleven gates, the drift report and the blind-run gap count are the evidence. Missing any of the four
means not done, and the document says so.

Coverage is stated and measured: `§0` carries the capability table, `scripts/capability_coverage.py` computes the
figure, and the bar is 80% of the inventory at `BUILDABLE`. The `§11` matrix classifies areas; the coverage table
scores capabilities; a delivery that reached only the runtime mechanisms reports that plainly and names what is left
and why (closed vendor internals, out of scope, or extraction not yet done). Never move a row to reach the number.
