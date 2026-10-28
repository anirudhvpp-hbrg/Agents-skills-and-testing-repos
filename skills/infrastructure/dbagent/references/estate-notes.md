# Estate notes relocated from MEMORY.md (2026-10-21)

These entries were always loaded before notes rewrite 1. They now load with this skill. Text is verbatim;
the always-loaded summary, where one exists, is named on each entry. Facts may be stale: check before acting.

## Former MEMORY.md #36 (summary now in: #dropbox.hygiene)

DBAgent v2.1 (built 2026-10-20) is MITRA's Dropbox persistence steward: runtime C:\Users\aniru\Documents\MitraHermes\dbagent (stdlib only, python -m dbagent), launcher bin\dbagent.cmd, watchdog bin\watch.cmd, skill 'dbagent', agent card Dropbox/MITRA/40 MITRA/40 Agents/dbagent/AGENT.md, spec 50 Capabilities/DBAGENT-ENGINEERING-SPEC-v2.1.md. Invariants enforced in code: authorisation is P∧S∧B∧V∧R (no confidence parameter), nothing is deleted (every removal is a rename into C:\Users\aniru\Pruning\<run-id>\), the active brain (0. AP Persistent AI Brain, Meeting Intelligence, 40 MITRA/00 Identity + 10 Memory, and the HERMES_HOME junctions) is a protected root the guard refuses by realpath, 3 failed repairs trip a breaker that only a human resets, and every mutation is journaled in a hash chain at %USERPROFILE%\Documents\MitraData\MitraHermesAgent\dbagent\journal.jsonl (verify with `journal verify`). Pruning root must sit outside the sync root or config refuses to start. 19 invariant tests pass.

## Former MEMORY.md #37 (summary now in: none)

Dropbox content_hash settled empirically on 2026-10-20 against live metadata (README.md, 4,536 bytes): the documented algorithm holds even for files smaller than one 4 MiB block — sha256 of the concatenated per-block sha256 digests, not a plain sha256 of the file. `python -m dbagent hash <p>` reports both conventions plus plain sha256, and `api hash-check --path /p` re-settles it per file. Estate baseline that run: 483,209 files, 175.2 GB in the sync root; 480 .db-wal/.db-shm inside Dropbox (critical), 124 .git dirs, 2,590 cache dirs, 36 jsonl over 100 MB; client RSS 1.4 GB with 4 established sessions.

## Former MEMORY.md #40 (summary now in: none)

DBAgent now attributes pointless syncing, not just notices it: dbagent/churn.py reads a copy of %LOCALAPPDATA%\Dropbox\instance1\sync_history.db, computes events/min, buckets events by top-level Dropbox path and flags same-path add/delete repeats; surfaced as `dbagent churn` (exit 1 on churn) and as a CHURN finding inside `dbagent watch`. Tested with 23 passing invariant tests.
