# Large repos, archives, and Windows mechanics

Depth that is only needed on some runs: how to read a several-thousand-file repo without drowning, and the
path mechanics that silently break extraction and gates on Windows.

## Reading a tier-L repo in parallel

One reader per area beats one long read, but only if each reader returns something checkable.

Areas that partition cleanly: execution core and spec format · server, API and persistence · governance
(policy, sandbox, approvals, secrets) · CLI and on-disk layout · clients and integrations · tests, CI and
benchmarks. Six readers cover a 6,000-file repo.

Ask each for exactly this, and nothing else:

1. MECHANISM, <=150 words: the causal path, not a feature list.
2. MODULE MAP: one line per load-bearing module or subpackage, with file count and role.
3. ANCHORED FACTS: 10-14 bullets shaped `claim - path/to/file.py:line`, only what was actually read.
4. INVARIANTS / PARAMETERS: fixed by design versus configurable, anchored.
5. NOT READ: what was skimmed or skipped and why.

Then verify before use, and verify the whole set, not a sample. Children report, they do not prove: an invented
`file:line` is the failure mode that survives review longest, because it looks exactly like a real one. In
practice most disagreements are *drift*, not invention — the symbol is real and the line is one to four lines
off. So resolve rather than discard: grep the symbol in the file, cite the line you found, keep the claim. Run
`scripts/check_anchors.py --repo <root> --doc <file>` after drafting; it flags anchors whose file is missing or
whose line is past the end and prints each resolved line, so the remaining question (does this line support the
claim?) is a read instead of a guess.

While readers run, write what does not depend on them: the census table, the orientation section, the
repository-shape section. Never idle waiting for a fan-out.

## Mode-B extraction fan-out

A deep specification needs substance (tables, signatures, DDL), not orientation, so partition by **section of
the specification** rather than by subsystem. Eight areas cover a server-plus-clients repository: event schema and
turn termination · agent-YAML contract (both shapes) · policy engine to pseudocode and CEL builtins · persistence
DDL plus the newest migrations · harness contract, process lifecycle and the id/alias registry · tunnels, auth,
event-batch and the SSE route · the complete environment table · callable surface with configuration resolution
and dependency contract.

Ask each reader for tables and nothing else:

1. every field with type, optionality, default, validation rule and meaning — no "see file";
2. signatures with parameter names, defaults, return type and raised exceptions;
3. the exact wire shape or SQL type, and the exact error string where one exists;
4. one acceptance case per path where the area has verdicts or branches;
5. a NOT DETERMINED list, each item with the one probe that settles it.

Cap the return at roughly 1,200 words per reader and say so in the brief, or the tables arrive as prose. The
parent then re-resolves anchors (see `check_anchors.py`), re-types the tables into the document, and carries the
readers' NOT DETERMINED lists straight into the UNKNOWN table — a reader's unknown is evidence about the source,
not a failure of the run.

**Long returns arrive trimmed.** A dense extraction comes back with its head and tail only; the full text is
written to a path in the footer of the result. Read that file for the omitted middle rather than re-dispatching the
reader, which costs the whole run again. Ask for the decisive tables (constants, state transitions, error strings)
first in the output so the visible head carries them, and only then the per-behaviour acceptance tests.

## Archives, not clones

A zip or tarball has no `.git`. The document's verified state is then the archive hash, not a commit:

```bash
sha256sum <archive>
```

Most host archives wrap the tree in one directory named after the repo, so extraction yields
`<staging>/<repo>/<repo>/…`. Flatten that before you start reading: it costs two path segments out of the Windows
budget on every file, and it makes every relative anchor in the document ambiguous about which root it is relative to.
State the anchor convention once in the Evidence section ("paths are relative to the component root") rather than
leaving a reader to infer it from the wrapper.
Say so in one clause — "no commit, branch or dirty-state claim is possible from an archive" — rather than
leaving a commit field blank, which reads as an oversight.

**Hash the whole set into one manifest before you write a line, and paste from it.** A 64-hex string is
unverifiable by eye, so a hash recalled rather than copied is a fabricated constant wearing the costume of
provenance. Write `<staging>/_sha.json` in the extraction pass, read the document's hashes back out of it as a
set, and reconcile the count — n documents, n distinct hashes, all members of the manifest — before depositing.

## Extracting an archive whose paths exceed 260 characters

A plain `zipfile.extractall` fails mid-run on deep snapshot fixtures with
`FileNotFoundError`/`WinError 3`. Two mechanics fix it, and both matter:

1. Prefix the **destination root** with the extended-length marker `\\?\` and extract file by file, creating
directories as you go. Python honours the prefix; a path object built by the shell does not.
2. Put the extraction in a saved `.py` file and run the file. Passing `\\?\` through `bash -c '...'` mangles
the backslashes into `\\?\` or a single `\?`, and the marker stops being a marker.

```python
import os, zipfile
src = r"C:\path\to\archive.zip"
dst = r"\\?\C:\scratch\extracted"
z = zipfile.ZipFile(src)
for info in z.infolist():
    target = os.path.join(dst, info.filename.replace("/", "\\"))
    if info.is_dir():
        os.makedirs(target, exist_ok=True); continue
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with z.open(info) as fi, open(target, "wb") as fo:
        for chunk in iter(lambda: fi.read(1 << 20), b""):
            fo.write(chunk)
```

## Retiring a deep extraction tree

The run's scaffolding is thousands of files and some paths exceed 260 characters, which is exactly where the
estate's ordinary delete path breaks (`FileNotFoundError` / `WinError 3` while stat-ing a deep entry). Retire it
the same way the estate retires anything — zip, verify, move to the shelf, then remove — but with long-path-safe
primitives throughout:

- walk and read with the `\\?\` prefix on the root, and write each entry with `zipfile.writestr(arc, data)`
  whose arcname is the forward-slash relative path (never `ZipFile.write`, which goes back through `open()`);
- sha256 every entry as you write it, then re-open the finished zip and re-check hash and size per entry, plus a
  set difference both ways, before touching the source;
- remove with a recursive walk over `os.scandir` on prefixed paths rather than `shutil.rmtree`, which hits the same
  limit;
- append the shelf's log row only after verification passes, so a failed run leaves no record implying a clean zip.

Do not "just clean up" with a plain recursive delete when the archive step is inconvenient: the whole point of the
shelf is that a wrong call stays recoverable, and an extraction tree is the one artefact that is trivially large
and genuinely worthless — which is precisely when the shortcut feels reasonable.

## Passing paths to native Python from git-bash

MSYS rewrites `/c/Users/...` arguments when a native program receives them, producing
`C:\c\Users\...` and a `FileNotFoundError` that looks like a missing file. Use native forward-slash paths,
`C:/Users/...`, for every argument handed to Python, git, node or another native binary; keep `/c/...` for bash
builtins only.

## Quoting LOC honestly

Generated clients, fixtures and long test corpora inflate line counts, so a headline LOC number can be an
order of magnitude off the hand-written core. Before quoting one:

- report lines per language and the file count they come from;
- list the largest individual modules, so the reader can see where the mass sits;
- give the core package's own count separately from tests and generated trees.

A number without its composition invites the reader to assume the core is as large as the total.

## Gate behaviour you will meet in practice

The gate script ships with these behaviours; knowing them prevents "why is it failing" loops.

| Behaviour | Rule |
|---|---|
| Single file or directory | `--docs` accepts both; section headings `## 0`–`## 6` satisfy G1 in file mode |
| Module coverage | exact by module up to 200 modules; above that, coverage is claimed per source directory |
| Entry points | CI workflows and build files are excluded; only executable entry points must be named |
| Env keys | scanned from shipped source trees only; test-, CI- and vendor-only variables are out of contract |
| Directory coverage | above 200 modules the claim is per source directory, so append a generated directory inventory |
| UNKNOWN | the probe must be on the same physical line (`settle`, `probe`, `resolve by`, `would confirm`) |
| Label vocabulary | a line containing `label` is exempt, so a sentence introducing the labels is not flagged |
| OBSERVED | an anchor must be on the same line as the word |

When a genuine gap fails the gate, fix the document. When a label reference or a wrapped sentence fails it,
fix the gate — weakening the prose to silence a checker is how a documentation standard decays.

## Mode-B gate behaviour (`spec_gate.py`)

Same discipline, stricter checks. Each one is a structural promise a reader needs, not a style opinion.

| Gate | Check | Common false failure and the fix |
|---|---|---|
| G1 structure | sections `## 0`–`## 12` present | a missing `## 12` also fails G10; keep thirteen top-level headings |
| G2 depth | every `### ` subsection of section 5 carries an `L5` acceptance block naming an `expected` result and an `L6` edge-case block | label the blocks in words and include the literal word `expected` in the result description; ensure mechanism IDs are contiguous C1..Cn |
| G3 enumeration | no `etc.`, `such as`, `and others` anywhere | quoting the standard's own wording still counts; paraphrase it with `specifically` or `including` |
| G4 self-sufficiency | URLs only inside section 9; no "see `<file>`" as payload | an install command with a raw URL is reproduced as its substance, with the URL kept in the evidence section. A **loopback default counts**: an env row reading `"http://localhost:8443"` is a URL outside §9 — write it as `loopback on port 8443`. **Git clone URLs count**: use `git@github.com:org/repo.git` instead of `https://github.com/...` in §7 |
| G5 evidence | no `READ`/`RAN` without an anchor, no `UNKNOWN` without a probe, each on the same physical line | a legend line naming the labels is exempt (`label` on the line). A `RAN … — blocked: …` line still needs its anchor on that line; a measurement that belongs to a different subject belongs in prose, not behind the `RAN` token. **Anchor extensions**: the regex recognizes only `py|ts|tsx|js|go|rs|java|rb|cs|kt|swift|toml|ini|cfg|json|ya?ml|sh|ps1|md|txt|tex|example` — citing `.prisma`, `.html`, or `.mjs` directly fails the gate. **Heading trap**: a heading named `### 9.3 UNKNOWN Table` contains the token `UNKNOWN` without `probe`, failing G5 — title it `### 9.3 Open Items (probe required)` |
| G6 matrix | section 11 has the required number of area rows, each with a legal status, plus a coverage claim | the row floor defaults to 20 — a small subject passes `--min-matrix-rows` at its real area count; a bare `TBD` is illegal |
| G7 callable surface | section 2 has a table with `Callable` and `Signature` columns, a field table exists, section 4 has states and transitions | prose called a "schema" or a "state machine" fails; the table headers are the contract. The **words must appear**: put `state machine` and `transition` in §4 itself (a heading reading `### 4.1 Supervisor` over a From/Event/Guard/To table still fails) |
| G8 environment | section 6 carries at least the baseline's row count of env keys (pass `--env-count`) | scale to the subject: a plugin with three keys passes `--env-count 3`; a prose summary of key groups is not a table |
| G9 drift | section 9's drift rows each carry a verdict (`RESOLVED-CODE-WINS` / `RESOLVED-DOC-WINS` / `UNRESOLVED-WITH-PROBE`) | agreement is not drift; only disagreements are listed, each with its verdict |
| G10 blind-run | section 12 states gap counts and `unresolved 0` | write counts as numbers; "no gaps remaining" prose fails |
| G11 discrimination | the document records that deleting one mechanism removed its own capability | needs a sentence shaped *cannot / unable to / no longer* followed within four words by *enable, reproduce, build, describe* or *specify* — "a rebuild would be unable to reproduce training" passes, "would instead implement the happy path" does not |

A mode-A document scores low here by design — the two gates measure different standards, so never present a
mode-A pass as evidence for a mode-B claim.

## Proving a gate can fail

Ship a synthetic fixture and a mutation harness rather than a promise: `tests/spec_gate_calibration.md` passes
11/11, and `tests/calibrate_spec_gate.py` breaks one thing per gate in a temp copy and asserts that gate goes red.
Eleven mutations, eleven catches, is the only acceptable calibration result — and it is the harness, not the
document, that a future editor should re-run after changing any check.

Two mechanics make the harness trustworthy:

- **Assert on the gate id, not on the exit code alone.** A mutation can trip a second gate as a side effect
  (removing section 12 also removes the blind-run report), so the assertion is "the target gate appears in the
  FAIL lines"; the extra failures are reported, not treated as noise.
- **Fail loudly if the baseline does not pass.** A mutation sweep against an already-failing fixture proves
  nothing; check exit 0 on the untouched fixture first and abort otherwise.
