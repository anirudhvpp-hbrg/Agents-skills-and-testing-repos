# Bulk repo triage — deciding what is worth adopting

For a folder of downloaded zips/repos where the question is not "is this safe" but "which of these
sixty is worth a place in the estate". Safety review (`skillspector`) answers safe; this answers suitable.

## Procedure

1. **Inventory without extracting.** One stdlib pass per archive, never expand 1 GB to read a README:
   shallowest README (first ~45 non-empty lines, drop badge/image/comment lines), manifests present
   (`package.json`, `pyproject.toml`, `setup.py`, `Cargo.toml`, `go.mod`, `CMakeLists.txt`,
   `requirements.txt`), `SKILL.md` count, top-level dirs, entry count, uncompressed bytes, extension census.
   Write every row to one JSON first; print summaries in batches of 25–30 so a timeout loses nothing.
2. **Count `SKILL.md`.** It is the only reliable signal that a repo is skill-shaped. 7, 21, 39 or 178
   SKILL.md means a skill collection to harvest selectively. Zero means code, a library or a course —
   judged on whether the capability is needed at all, not on its quality.
3. **Census the languages before believing the README.** A Go/Rust/C++/eBPF system needs a path on this
   host; a Linux-kernel-level tool has none on a Windows gateway.
4. **Reconcile the counts.** Buckets must sum to the file count, and the artifact states the arithmetic
   (`62 = 5 + 6 + 11 + 40`). A disposition that does not add up is an unfinished review.
5. **Check redundancy against the live estate, not against memory.**
   - Real skill count: `find <Skills root> -name SKILL.md | wc -l` — the directory count understates it.
   - Already-installed binaries: `C:/MITRA/bin`, `C:/MITRA/tools` before recommending a download.
   - Already-satisfied packages: `C:/MITRA/venv314/Scripts/python.exe -c "import X"` — probe it.
     Package state and Smart App Control verdicts change; an older note is not evidence.
6. **Artifact, then nothing destructive.** Disposition goes to `Downloads/Mitra Artifacts` with a date
   prefix. The source folder is not deleted or moved in the same pass — that needs the owner's approval.

## Decision buckets

| Bucket | Test |
|---|---|
| Adopt now | skill-shaped, fills a named gap, runs on this host |
| Conditional | needs a written, named trigger (a federation decision, an active migration, Docker installed). An unconditional "maybe" is a skip |
| Already covered | a binary already installed, a package already importable, a paid licence for something already done with a free tool |
| Skip | research/systems/frontend repos with no skill shape; content that is curriculum source, not a capability |

## Judge shape, not the README

- **A filename is not an identity.** A `SSH` repo is a face detector; a `hermes-static` repo is React
  Native's JS engine; a "headless" sweep pulls headless CMS, headless UI kits and face detectors alike.
  Read the README before classifying anything.
- **A keyword sweep is not a curated set.** Name that plainly instead of grading 62 repos on effort —
  the honest finding is usually "5 useful, 40 noise", and saying so is the value.
- **Frontend libraries are not capabilities** for an estate whose deliverables are single-file HTML
  decks: UI kits, table cores, CMS platforms, service-worker tooling all fail the shape test unless the
  deliverable itself is an app.
- **EOL or archived is a skip** regardless of merit — a deprecation banner in line one settles it.
- **Curriculum is content, not capability.** A published course repo is source material for a learning
  design, never a skill to install.

## Measurement before volume

When the gap is discovery or routing, adopt the **evaluator before the skills**. Adding N skills to a set
with no routing measurement is the failure mode, not the fix. `skill-reach` (`reach lint`,
`reach overlap --suggest`, `reach eval --agent keyword`) runs offline at zero API cost; a new skill lands
only after the measurement says its triggers are distinct from the ones already installed.

## Output shape

Verdict in sentence one, carrying the counts. Then one line per adopt item naming the gap it fills, then
conditionals each with its trigger. Close with the coverage clause — "read at README/manifest/SKILL.md
level, nothing executed" — because a fit judgment is not a tested verdict, and never present it as one.
