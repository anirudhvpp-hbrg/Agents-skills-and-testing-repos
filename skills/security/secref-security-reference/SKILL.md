---
name: secref-security-reference
description: Use when handling security questions or code scans; local OWASP.
version: 1.0.0
author: MITRA
license: MIT
metadata:
  hermes:
    tags:
      - security
      - owasp
      - code-review
      - offline
    related_skills:
      - requesting-code-review
      - grounded-citations
---

# secref: local security reference and fast rule scan

Two jobs, one CLI: `secref q` answers a security question from 24,000 indexed
OWASP chunks in milliseconds with no network, and `secref scan` runs a
16-rule pack over a code tree in tens of seconds.

## When to Use

- A security question about a known technique (password storage, JWT, SQL
  injection, file upload, session management, mobile/API testing).
- A code review or pre-commit gate where you need cheap signal before the
  expensive review.
- The line is throttled, offline, or the user wants an answer without waiting
  on page loads.

Not for: live CVE lookups, exploit availability, or anything needing today's
advisories — the corpus is a snapshot of the repos in
`Dropbox\Skills and Repo\Cybersec` and never updates itself.

## Commands

```
secref q "password storage" -k 5              # ranked hits with snippets
secref q "JWT rotation" --repo cheatsheets     # one source repo
secref q "file upload" --full                  # full chunk bodies
secref scan PATH [--json] [--only tls] [--jobs 8]
secref stats                                   # chunks per repo
secref index [--src DIR]                       # rebuild from the corpus
secref selftest                                # 21 checks, exit 0 = pass
```

The tool is `C:\MITRA\tools\secref\secref.py` with shims `~/bin/secref` and
`~/bin/secref.cmd`. Corpus text sits at `C:\MITRA\refs\cs\<repo>\` (extracted
from the zips, text files only); the index is `secref.db` in the tool dir.
Both are local on purpose: a SQLite file inside Dropbox resyncs endlessly.

## Measured behaviour (2026-10-23, this laptop)

- security corpus only: 24,488 chunks from 3,735 files in 2.0 s, 43 MB db
- whole estate (cs + repos): 808,948 chunks from 50,650 files in 440 s, 1.05 GB db
- whole estate including code trees (`--all-code`): 1,486,119 chunks from 173,551
  files in 800 s (clean run), 2,687 MB db
- the case for the big index: `where is sqlite journal mode set` returns no match on
  the docs index and 3 hits on the full one. Code questions need `--all-code`;
  latency is 20–95 ms vs 2–39 ms, both under the 100 ms where lookup stops feeling instant.
- build a new index into a separate file and test it before swapping:
  `index --all-code --db secref-full.db`, then `SECREF_DB=<path> secref stats|q|selftest`.
  The build drops and recreates tables in whatever file it is pointed at.
- query on the 1 GB index: 9.8 ms; on the security-only index: 2 to 13 ms
- scan: 8,737 files in 46 s, 222 findings
- same five OWASP pages fetched from the web: 2.3 s / 482 KB on a 4 Mbps line

## Repos indexed

Two source trees, set by `SECREF_SRC` (default `C:\MITRA\refs\cs`) and
`SECREF_SRC2` (default `C:\MITRA\refs\repos`).

- `cs/` — full text of the OWASP repos: cheatsheets, wstg, mastg, goscp, top10, vmg,
  opencre, nettacker (read-only reference).
- `repos/` — documentation only (`.md/.rst/.txt`) from every zip under
  `Dropbox\Skills and Repo`, extracted by `extract_repos.py`. Source code in that
  tree is deliberately not indexed: 180k more files bought noise, not answers, and
  grep already covers code.

Rebuild the extraction with `python extract_repos.py` (resumable: each finished zip
leaves a `.done` marker). Add code trees with `index --all-code` and expect a
multi-GB db for it.

## Tuning the rule pack (do this before quoting any count)

1. Run one pass that buckets findings by rule with three samples each, over a real
   repository — not over the fixtures.
2. For every bucket ask: would a reviewer act on these three lines? If not, the rule is
   noise and the headline count is a lie. Tighten or drop the rule; never widen it to
   recover recall you did not measure.
3. Apply the traps that cost the most precision:
   - `eval|exec` also matches `.exec()` on a JavaScript RegExp: negative look-behind for
     `.` and word characters.
   - `execute(… f"…")` fires on `PRAGMA` and table-name interpolation that carries no
     user data. Keep `+`, `%` and `.format(` alternatives; drop the bare f-string one.
   - Keyword rules need word boundaries: `token` matches inside `tokenizer_name`;
     `\btoken\b` does not.
   - Secret-assignment rules need a placeholder exclusion list (example, dummy, changeme,
     your_, test, sample, fake) plus a charset and length floor, or every test fixture
     reports as a leaked key.
   - A "secret in a log line" rule must match an interpolation (`{…}`, a `%s` argument,
     a trailing positional argument), never the word appearing anywhere in the call.
4. Re-run `selftest` after every edit — it plants a bad sample per rule and asserts benign
   lines stay quiet. Add a precision case for each false positive just fixed.
5. Report the number only after the pass. Halving or better the raw count on the same
   corpus is the normal size of the correction.

## Pitfalls

- **FTS5 syntax is not a search box.** Bare `-`, `:`, `*` and quotes are
  operators. Quote phrases or drop the punctuation.
- **Rules are triage, not proof.** Every finding needs a human read: `inject.eval`
  also fires on Node's `child_process.exec`, and `crypto.weakhash` is harmless
  for cache keys. Report counts as leads, never as vulnerabilities confirmed.
- **Prose false positives survive.** Documentation lines that quote
  `os.system(` or `shell=True` still match. Skim the file before believing a hit.
- **Do not raise severity by rule name alone.** `deser.yamlload` on a config file
  the user owns is not the same risk as on uploaded content.
- **Windows paths:** native tools need `C:/...` paths; MSYS `/c/...` fails for
  the venv314 interpreter.
- **Scanning the tool itself** flags its own selftest fixtures; that is expected.
- **Threads do not rescue a big scan.** The work is regex-bound and holds the GIL:
  `--jobs 8` took 58 s down to 46 s over 8,737 files. Bound the target to the changed
  subtree instead of raising jobs, and run estate-wide scans in the background.
- **Never `unlink` the db before a rebuild.** A stale handle (or Windows still
  closing a 2 GB WAL) makes `unlink` fail with WinError 32 and the run dies after
  minutes of work. `index` now drops and recreates the tables inside the same
  connection instead, and inserts in 4,000-row batches so a crash cannot leave
  700 MB of rows only in RAM.
- **WAL size is not db size.** Before checkpoint the `.db` stays at 4 KB while
  `secref.db-wal` carries gigabytes. Watch the log lines, not the file.
- **Dedupe matters.** 6,717 files of the 57k in `repos/` were byte-identical
  copies of another file; the sha1-of-chunks filter drops them before insert.
- **`repos/` holds third-party code**, including clones whose names and licence
  terms have nothing to do with this estate. Cite a hit by path, do not adopt its
  content as MITRA's own.

## Working with it

1. Question first: `secref q` before `web_search`. Cite the repo and file path the
   hit came from (e.g. `cheatsheets/Password_Storage_Cheat_Sheet.md`), because
   the corpus is a local copy and the user may want to verify against owasp.org.
2. Code work: `secref scan` on the changed subtree, not the whole repo, then read
   the high rows. Add rules by editing `RULES` in `secref.py` and re-running
   `selftest` (it plants a bad sample per rule and asserts benign lines stay quiet).
3. After editing rules, re-run `selftest` before trusting a scan result.
