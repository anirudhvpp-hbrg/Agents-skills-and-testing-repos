---
name: skill-reach
description: "Use when skills may misroute. Measure and fix reach."
version: 1.0.0
author: Claude Code (absorbs google/skill-reach 0.1.0)
license: Apache-2.0
metadata:
  hermes:
    tags: [skills, routing, evaluation, lint, collision, self-improvement]
    related_skills: [skill-security-review, estate-inventory-lookup, hermes-agent-skill-authoring, evaluation-run]
---

# skill-reach — measure whether a skill is reachable

Full purpose, from upstream: an evaluation suite for AI agent skill routing,
collision detection, multi-step trajectory evaluation, and description optimization.
It measures the discovery and selection phase — whether an incoming request routes to
the right skill when rivals are resident.

The estate carries 150+ skills. A skill nobody routes to is dead weight, and two skills
with the same trigger are worse than one. `reach` is the measuring instrument: it reads
the installed catalog and reports which skills compete for the same requests.

**Law it serves:** a card that is read beats ten that are not. Reach finds the cards that
cannot be read because a neighbour owns the trigger.

## Where it runs

`C:\MITRA\venv-reach\Scripts\reach.exe`, shimmed as `reach` on PATH (`~/bin/reach`).
It has its own venv on purpose: skill-reach needs `rich>=15` and `pydantic>=2.14`, and
`C:\MITRA\venv314` pins `rich==14.3.3` / `pydantic==2.13.4` for mitra-hermes. Installing it
there downgrades the harness runtime and `uv pip check` starts failing. Never install it
into venv314, venv313, the staging venv or the live gateway env.

Version 0.1.0, Apache-2.0, from google/skill-reach.

## The commands that earn their keep

All four are offline — no model calls, no tokens, no API key:

| Command | Answers |
|---|---|
| `reach lint <skills-root>` | Do the manifests parse, are names unique, is each description inside the runtime limits |
| `reach overlap <root> --top 40` | Which skills compete for the same requests, and who is the nearest rival |
| `reach overlap <root> --skill <name> --suggest` | A rewritten description for this skill that moves it off its rival |
| `reach eval <skill> --agent keyword` | Does a query set route to this skill, with lexical matching only |

The skills root is the live tree: `C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/Skills`.

```sh
reach lint "C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/Skills"
reach overlap "C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/Skills" --top 40
reach overlap "C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/Skills" --skill math-engine --suggest
```

## Diagnose the pair before choosing the fix

High overlap has three causes and only one of them is a wording problem. Find the cause before
touching a description — prose cannot fix a duplicate.

| Cause | How to confirm | Fix |
|---|---|---|
| One document generated twice | `diff a/SKILL.md b/SKILL.md` — only the name, H1, description and link lines differ, and both end in a generator comment | Retire the lower-value card. No rewrite makes two identical files route apart |
| A dead registry stub | Both files are the same shell with different `capability:` ids, and `grep -rl '<id>' C:/MITRA/tools` finds nothing for one of them | Retire the stub whose capability does not exist |
| Two real procedures sharing vocabulary | Bodies differ in length and both carry method | Rewrite the trigger so each names its own object. Do not merge unless a diff shows one body contains the other |

Two commands settle most pairs in under a minute:

```sh
cd "C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/Skills"
diff mitra/<a>/SKILL.md mitra/<b>/SKILL.md | head -40
grep -rl "evolve.propose" C:/MITRA/tools --include=*.py | head
```

Report by cause, not by pair: "three faults produce five rows" is the finding; five rows in a
table is only the symptom list.

**Recognise the registry shell.** A card of exactly 28 lines whose body is a title, a one-line
description, a risk line and "Call the `X` capability" is a pointer generated from the capability
registry, not a skill. They rarely collide (they say too little to compete) but they answer
requests with instructions to call something the install may not carry. The estate ruling is that
pointers may route, only content may know — so per family either write the method in or collapse
the family into one router card. Do neither silently. Find shells by the generator comment, not by
the overlap score: a specific one-line description scores low against its siblings, so waiting for
0.45 misses the family. If a real skill already names the capability id, fold the shell into that
skill. If the survivor omits the id, confirm the function exists in the tool, add the id, then retire. Do not retire a shell whose id is in neither the survivor nor the tool. Do not staple orphan shells from different families into one card. Two shells whose names
differ by one token but whose `capability:` ids differ are a rename, not a merge.

The survivor description stays inside the 60-character index budget and names the call, not the shared family noun. A card described only as memory collides with the skill that already owns that noun. Put the folded trigger words in a body table. The index will not see them.

## What to do with the output

1. **Overlap above about 0.45** — the descriptions compete. Diff the bodies before choosing.
   Merge only when the diff is a title and a swapped id, or one file contains the other.
   Otherwise rewrite the trigger. Different CLIs, file formats, and pipeline stages stay
   split even above 0.45.
2. **Overlap 0.30–0.45** — watch. Shared vocabulary is often legitimate (two windows skills
   will share "windows"). Only act when a real query would land in the wrong place.
3. **Overlap below 0.30** — leave alone.
4. **Re-measure after every description edit, and look at the whole family.** Clearing one
   collision routinely creates another against a different neighbour: rewording a skill moves it
   away from its rival and toward whatever vocabulary it now shares. Change one description, run
   `reach overlap --all`, and check every pair involving that skill — not just the pair you were
   fixing. Two or three passes is normal; stop when the family is at or below ~0.40 and the
   descriptions still name their real triggers.

When the pair is genuinely the same job (two cards for one procedure), merging beats rewording —
no description rewrite makes two identical skills route apart.

`reach overlap` is lexical only. It says two descriptions look alike; it does not say the
agent misroutes. `reach eval --agent keyword` is the cheap empirical check; a live-agent
`reach eval --agent claude-code` costs tokens and runs real processes, so only use it on
skills you already control.

## Read the numbers honestly

Static overlap does not predict routing. Report what was measured: "N skills, M pairs above
0.45, baseline before/after" — never "the skills now route correctly."

## Importing a third-party skill

Copy the directory in; do not retype the body. Then:

1. **Put it in the right category** under the skills root (`cloud/`, `security/`, `software-development/`) — a new category folder costs nothing, a wrong one makes the family unreadable.
2. **Rename the directory to the frontmatter `name`.** `reach lint` reports `name-mismatch` otherwise, and the estate convention is hyphens: `egm-review`, not `egm_review`.
3. **Rewrite `description` to 60 chars or fewer, trigger first**, and keep the upstream wording as an `_Upstream description: …_` line under the H1 so nothing is lost.
4. **Run `reach lint`.** Two errors are routine on import and both are cheap:
   - `name-mismatch` — directory and `name` disagree (step 2).
   - `unbounded-attractor` — a bare "all" with no domain ("until all findings are resolved") reads as a catch-all; name the object instead.
5. **Confirm the index took it.** The harness rewrites `%HERMES_HOME%/.skills_prompt_snapshot.json`; the new name must appear there. `skills_list(category=...)` is the readable check, and it also proves the description survived the budget.
6. **Then `reach overlap --all`**, because one new skill can move an existing pair — `agent-platform-skill-registry` and `agent-platform-prompt-management` collided only after both landed.

A vendor skill body that references a relative path outside its own directory (`../../docs/…`) will look broken after the copy. Either check that the directory is self-contained before moving it, or fix the pointer — do not ship a skill whose own instructions point at a file that is not there.

## Pitfalls

- **`reach overlap` is nearest-rival, one row per skill.** Deduplicate reciprocal pairs before counting — the row count is not the pair count. `reach cluster` partitions for routing scope; cluster membership is not a merge recommendation.
- **`empty-skill-directory` info lines are noise here.** The estate nests skills as
  `category/skill/SKILL.md`, so every category folder is reported as containing no
  SKILL.md. 19 such info lines on a clean tree is expected, not a defect.
- **Never `uv pip install` it into a shared venv.** It silently upgrades pydantic and rich.
  If that already happened: `uv pip uninstall skill-reach`, then
  `uv pip install "pydantic==2.13.4" "rich==14.3.3"`, then `uv pip check` — mitra-hermes
  pins both and reports incompatibility otherwise.
- **Do not install into the uv-standalone Python 3.14.** Smart App Control blocks that
  build; the venv-reach env is created from the signed
  `%LOCALAPPDATA%\Programs\Python\Python314\python.exe`.
- **Descriptions must fit the 60-char index budget.** A 200-char description is truncated to
  57 chars plus an ellipsis in the skill index, which destroys the routing signal before
  overlap is even measured. Trim on install, then lint.
- **Probing untrusted skills with a live agent runs real code.** Use `--agent keyword` for
  anything not already vetted. `reach` prompts for confirmation and fails closed in
  non-interactive runs unless `--yes` is passed — do not pass `--yes` on unvetted skills.
- **A retire is the owner's decision, not a cleanup.** Merging or removing a skill changes
  procedural memory, so put the evidence in front of Anirudh and let him say yes; description
  rewrites are small standard edits and can be applied and logged. A yes applies only to the merge table you asked him to approve. An optional retire named beside that table is not approved.
  `python C:/MITRA/tools/to_delete.py <paths...> --reason "..."` zips to the `to delete` shelf,
  verifies every entry by sha256, then removes the source. Run it with `--dry` first, and stop if the dry item count is not the approved count.
  On a synced skills root, a verified zip is not the live count. Re-list the retired directory names before you report the tree or copy it into a snapshot — a sync client can write the shells back within minutes, and the next copy will publish them again. Bind every count to one tree (live or clone).
- **Parse a command before publishing it.** Writing a CLI call into a decision sheet from memory
  produces flags that do not exist (`to_delete.py` takes positional `paths` plus
  `--reason/--batch/--keep/--dry`; there is no `--paths`). Run `--help` on the tool first; the
  owner may paste a wrong command from the doc an hour later with nobody watching.

## Baseline, 2026-10-25

157 skills (138 before the imports below), 0 lint errors, 0 warnings. `reach --version` = 0.1.0;
`reach overlap` with no `--skills` path discovers from precedence, but pass the tree explicitly.
That collision list is historical. Re-run `reach overlap --top 20` before acting. Do not merge a pair whose files are no longer in the tree.
