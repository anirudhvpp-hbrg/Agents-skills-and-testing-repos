# Harvesting skills out of an external repo sweep

Use when handed a folder of downloaded repos, zips, papers or decks and asked what is worth
adopting. The deliverable is a decision per item plus a small number of installs — not an install
per item.

## 1. Inventory before reading

Never open the archive tree file by file. Read the manifests.

```python
# every SKILL.md in a zip, without extracting
import zipfile
z = zipfile.ZipFile(p)
[n for n in z.namelist() if n.lower().endswith("skill.md")]
```

For repos without skills, read the shallowest README (first ~40 non-empty lines) plus the presence of
`package.json` / `pyproject.toml` / `Cargo.toml` / `go.mod`, the file count and the extension histogram.
That is enough to tell a library from a research dump from a skill pack.

For a folder of documents, triage at first-two-pages depth:

```sh
# native tools need native paths or a cd first; MSYS /c/... is not translated
/mingw64/bin/pdftotext.exe -layout -f 1 -l 2 "<file>.pdf" "<out>.txt"
```

Office files need no converter — they are zips:

```python
import zipfile, re, html
xml = zipfile.ZipFile(p).read("word/document.xml").decode("utf-8", "replace")   # .docx
xml = zipfile.ZipFile(p).read("ppt/slides/slide1.xml").decode("utf-8", "replace")  # .pptx
print(" ".join(html.unescape(re.sub(r"<[^>]+>", " ", xml)).split())[:400])
```

## 2. Classify every item, reconcile the count

Four buckets, and every item lands in exactly one. Sum them to the file count before reporting.

| Bucket | Test | Action |
|---|---|---|
| **Adopt** | Carries a mechanism the estate lacks, and the mechanism survives being lifted out | Install, then measure |
| **Conditional** | Useful only when a named trigger arrives (a migration, a network service, a licence) | Do not install; record the trigger |
| **Already covered** | The estate runs an equivalent already | Skip; name the equivalent |
| **Skip** | Research code, EOL frameworks, a curated list with no code, frontend libs for a different job, low-tier papers | Skip; one clause why |

Watch for the two traps that inflate adoption:

- **A curated list is not code.** A repo of links (`awesome-*`, `Headless*`) contributes nothing
  installable.
- **A document is not a skill.** Papers and decks become either a `references/` file under an existing
  skill or a *method* skill. Do not mint one skill per paper.

Also check for exact duplicates (same size, same name, one a copy) and for market/industry documents
that are years stale — a 2016 market number quoted in a current deck is a defect, not evidence.

## 2b. Carrying a procedure is not the same as installing a package

When the adopted item is a *procedure* (a diagram grammar, a planning discipline, an output style),
the skill body must carry the steps. A body that says "read SKILL.md from `<Downloads>/<clone>`" is a
bookmark, not a skill: the clone sits outside the skill tree, gets pruned or moved, and the next
session pays a path guess plus a read before it can begin.

- Copy the working material **into the skill directory**: `references/`, `scripts/`, `templates/`.
  Leave behind only the sample gallery, screenshots and example outputs, which are not needed to do
  the work.
- Write the decision rules in SKILL.md itself: the type or mode table, the budgets, the bans, the
  checks. Depth that is only sometimes needed goes to `references/<topic>.md`.
- Then forbid the fallback in one line ("do not read the downloads clone") so a later session cannot
  regress to the bookmark behaviour.
- Keep the surface rules the estate already owns. A figure skill decides the figure; it does not
  override the client page shell or the house palette.

**Reconcile stale claims after the copy.** Grep the new body for assertions about what exists
("X was not found", "not installed", "no support for") and check them against disk before shipping a
single one. A stale negative outlives the incident that produced it and misroutes every later session.

**Never point a "safe" skill at a clone root that also holds trees you refused to adopt.** The next
agent reads the root, not your review notes.

## 2c. Reconcile the counts before triaging anything

An external collection usually carries its own backups (`skills.orig/`, `_archive/`, `*.bak`).
Establish which directories are live before counting candidates, or the report inflates the batch and
you review the same skill twice:

```python
import glob, os
names = lambda pat: {os.path.basename(os.path.dirname(p)) for p in glob.glob(pat, recursive=True)}
orig = names('skills.orig/**/SKILL.md')
live = {n for n in names('*/**/SKILL.md')}
print(len(orig), len(live), len(orig - live), len(live - orig))
```

`orig - live` empty means the backup folder is a strict subset — call it a backup in one clause and
triage only the live set. Then reconcile: `find . -name SKILL.md | wc -l` must equal
backup + live, and the live count must equal adopt + conditional + already-covered + skip.

## 2d. Probe the estate by mechanism before the adopt call

Names lie in both directions. Two probes decide the bucket, both cheap:

- **Read the live umbrella, not its title.** `grep -rl --include=SKILL.md -iE '<mechanism>' "<skills-root>"`
  with the machinery rather than the capability name (`ocr`, `marker-pdf`, the binary the candidate
  wraps). An existing skill can hold the whole method in a `references/` file while its 60-char
  description never mentions it.
- **Check the disk, not the session index.** A skill can sit on disk and be absent from this session's
  skill list, and a candidate can already be installed under a category you did not expect. `find
  "<skills-root>" -maxdepth 2 -name "<candidate>"` settles it.

Report the equivalent you found ("`pdf` skill, `references/ocr-extraction.md`") so the skip is evidence,
not an impression.

**When a candidate shares a name with an estate skill, diff the two files before deciding anything.**
Compare line count and bytes on both sides, and check which is newer by mtime:

- identical → no drift, nothing to absorb, say so with the pair count (`46 of 48 name-matched pairs are
  byte-identical`);
- different → one is a fork. The estate copy is often the newer and richer one: a 218-line skill that
  routes into 2,739 lines of `references/` beats a 1,111-line monolith of the same name, and absorbing
  "upstream" over it destroys the split. Absorb only the sections the estate copy lacks, and name the
  fork in the report so the next sweep does not re-litigate it.

## 2e. Normalize the copy for this estate, then verify it loads

A lifted skill arrives written for someone else's install. Three rewrites, all mechanical, all in the
same pass as the description trim:

1. **Dead pointers** — `related_skills:` entries, "see the bundled `<name>` skill", `../` links. Replace
   with the live equivalent or the docs URL; never ship a pointer to a skill you chose not to install.
2. **CLI and paths** — the estate command is `mitra` (or `python -m hermes_cli.main`), not `hermes`;
   `$HERMES_HOME` is the profile directory under `Documents\MitraData\MitraHermesAgent`, not `~/.hermes`
   or `%LOCALAPPDATA%\hermes`. Confirm with `mitra config path` before writing the path into a skill.
3. **Persona and orchestration references** — a family that ships its own orchestrator (`monarch/`, a
   role mesh, an adjudicator) points inward at skills that are not installed here. Rewrite to the
   estate's agents (`40 MITRA/40 Agents/<name>/AGENT.md`) or drop the section.

Then prove the load: `mitra skills list | grep -i <fragment>` (the name column truncates near 19 chars,
so a fragment) plus `skill_view` per installed name. Only the `skill_view` result proves the body parsed.

## 2f. A note, audit or report is not a skill — file it, absorb only the mechanism

"Absorb these files" usually arrives as a mix of skills and notes. Notes take a different path: the file
gets filed at its canonical home, and only the *mechanism* inside it is absorbed into a skill.

1. **Check already-absorbed before copying.** A handed-over note is often a draft of something the estate
already holds: `sha256sum` it against the estate copy, and check whether a shipped script already does what
a one-off `.cmd`/`.ps1` in the batch does (`find <skills-root> -path "*/scripts/*"`). Half of one batch
was already filed byte-identical or already superseded by a script — copying again would leave two
versions of the truth.
2. **Verify every claim against live state before it enters a skill.** Audit notes age badly: a census
saying "no compiler on this host", "the runtime is X", or "the manifest is archived at <path>" was true on
the day it ran. Re-probe — does that directory exist, is that binary on PATH, which interpreter is live —
and absorb the mechanism, never the snapshot. A stale negative shipped into a skill misroutes every later
session, which is the one thing a skill must not do.
3. **File where the reader will look.** Harness-internal notes and manifests go to the ops notes' subject
folder, and the path goes into the rollback line of the skill that needs them; client and technical
reports go to the shelf under format-then-domain. Copy, do not move; the artifacts-shelf original stays.
4. **Report what was rejected and why.** "Already superseded by `scripts/rescan-displays.cmd`" is a result.
Silence reads as an oversight, and the next pass re-investigates it.

## 3. What to write down

Two files, different purposes:

- **The review** — the per-item disposition table plus the recommendation and the coverage statement
  (how deep each item was actually read). Goes to the artifacts folder.
- **The install record** — what landed where, the two or three things that fought back with the exact
  recovery commands, and the before/after measurements. Goes to the ops notes for the subject.

Both must say what was *not* verified. "19 skills resolve through `skills_list`" is a fact;
"the skills work" is not, when no skill body was executed.

## 4. Measure, then finish

The install is not done until `reach lint` and `reach overlap` have run on the new tree and the delta
is stated against the pre-install baseline (see SKILL.md step 0 and step 7). Retuning one description
to clear a collision routinely creates a new one against a different neighbour: re-run overlap after
every edit and look at the whole family, not only the pair you touched.

## 5. Leave the source alone

Deleting or moving the source folder is a separate, owner-approved action. Report its size and
propose a disposition; never fold cleanup into an install.
