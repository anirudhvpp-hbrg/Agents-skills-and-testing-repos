---
name: estate-inventory-lookup
description: "Use when asked whether a skill, agent or artifact exists."
version: 1.0.0
author: Mitra Hermes
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [estate, inventory, agents, skills, registry, artifacts, sessions]
---

# Estate inventory lookup

## When to Use

Load this when the user asks any of: "did I build X yesterday", "check for <name>", "do we have a skill for
Y", "where did that agent go", "do notes exist for this folder / file / set" — or before building,
installing or noting anything that may already exist. Also load
it when a previous answer of yours said "no such skill" and the user then named something you did not find.

Answers "did I build X", "do we have a skill/agent for Y", "check for Z", and — with the section below —
"do notes already exist for this folder or file" — and answers it before anything new gets built. The failure
this skill prevents is a confident "no such skill exists" about a capability that has been sitting in the
estate as an agent card and a registry entry, and the mirror failure of writing fresh notes for material the
corpus already covers.

## Answer shape

Sentence one: exists / exists in part / does not exist, with the artefact path. Then its **state** on the
ladder below, then what is missing, then the next action. Coverage is one clause in the same reply — which
roots were searched and which were not (#user.coverage).

## State ladder — report the rung, never just "built"

1. **Spec only** — a source document describing the capability, no implementation.
2. **Card / draft** — `AGENT.md` or `SKILL.md` exists, nothing has run it.
3. **Registered** — the capability id is in the registry; still no evidence it works.
4. **Exercised** — a run produced its real deliverables on disk (package folder, tests, report, log).
5. **Verified** — that run's tests passed and the tally is recorded with its environment and date.

Card + registry entry with no package on disk is rung 3, and saying "it's built" there is a real failure.
Name the missing evidence instead: which expected files are absent.

## Search order (cheap to expensive; stop when you can name the artefact)

1. **Capability registry** — one JSON file, the fastest whole-estate check, and the only place an agent
   shows up in machine-readable form:

   ```bash
   python - <<'EOF'
   import json
   p = r"C:\Users\aniru\Dropbox\MITRA Memory\system\capabilities\registry.json"
   d = json.load(open(p, encoding='utf-8'))
   items = d if isinstance(d, list) else d.get('capabilities', d)
   items = list(items.values()) if isinstance(items, dict) else items
   for c in items:
       if 'TERM' in json.dumps(c).lower():
           print(json.dumps(c, indent=1)[:900])
   print('total', len(items))
   EOF
   ```

2. **Agent cards** — `C:\Users\aniru\Dropbox\MITRA\40 MITRA\40 Agents\<name>\AGENT.md`. `ls -1` the
   directory first; each card's frontmatter carries `name`, `aliases`, `description`, `source` (who asked for
   it and when) and `links`. The card is also where the build decision is recorded — often "why an agent and
   not a skill" — so read it before proposing a different form.

3. **Skills** — `$HERMES_HOME/skills` (a directory junction into `Dropbox\0. AP Persistent AI Brain\Skills`):
   `ls -1` the categories, then `grep -ril "<term>" --include=SKILL.md "$HERMES_HOME/skills"`. Use
   `skills_list` for descriptions, but never as the only check: it is blind to agent cards, to anything in a
   non-default profile, and to skills the curator has not loaded.

   Then check the **reference layer**, which that grep cannot see: an umbrella carries whole topics in
   `references/`, so neither its description nor its body need ever use the word.

   ```bash
   find "$HERMES_HOME/skills" -path "*/references/*.md" | sed 's|.*/references/||' | sort -u | grep -i <term>
   ```

   A hit there is the answer, and the reply names the file (the `native-mcp` reference inside the
   `hermes-agent` skill) instead of claiming nothing covers it. Run this before proposing any install: a new
   skill duplicating a 438-line reference is worse than the gap it thought it was filling.

4. **Artifacts shelf** — `C:\Users\aniru\Downloads\Mitra Artifacts`: `ls -1dt *<TERM>*` and `ls -1t | head`.
   Date-prefixed folders are the evidence that a capability actually ran, and a folder holding only
   `provenance/` or one stray file is the signature of a run that stopped.

5. **Source shelf** — `C:\Users\aniru\Dropbox\1. All Important Docs` (and `Chatgpt Capabilities` inside it)
   holds the spec the capability was built from. Grepping a distinctive phrase from the remembered brief
   finds the spec even when the implementation was renamed.

6. **Session history** — this profile's `state.db`, by day and by content:

   ```bash
   cd "$HERMES_HOME" && python - <<'EOF'
   import sqlite3, datetime
   c = sqlite3.connect('state.db')
   for r in c.execute("select id,title,started_at,last_activity_at,message_count from sessions "
                      "order by last_activity_at desc limit 30"):
       print(r[0][:26], datetime.datetime.fromtimestamp(r[3] or r[2]).strftime('%m-%d %H:%M'),
             r[4], '|', r[1])
   EOF
   ```

   Then narrow: `where m.role='user' and m.content like '%<term>%' and m.timestamp > strftime('%s','<date>')`,
   joined to `sessions` for the title. Filtering on `role='user'` drops subagent and recall noise.

7. **Other harnesses** — `~/.codex/sessions/YYYY/MM/DD/*.jsonl` and `~/.claude/projects/*/*.jsonl` when the
   work may have been done by another CLI. Read user turns out of the JSONL with a short Python pass rather
   than grepping raw lines.

## Do notes exist for this material?

A folder arriving with "write notes on this" is a lookup before it is a writing job: the corpus may already
cover it, often from another copy of the same folder. Three places answer it, and none of them is the notes
themselves.

1. **Registers** — `0. AP Persistent AI Brain/0.  AP Knowledge Base/Support Folders/registers/*.sources.json`.
   Each entry's `ref` holds the real path (or a neutral handle) and `what` describes the source, so
   `grep -ril "<folder fragment>" registers/` finds every note that registered anything under it.
2. **Manifests** — `Support Folders/sources/<NOTE_ID>/MANIFEST.csv`, one row per source file with bytes and
   SHA-256. Match candidate files by name here; this is the only layer that can prove which copy was read.
3. **Ledger** — `Final Notes/LEDGER.csv` plus `index/ledger_meta.json` describe each note in prose, which
   catches notes whose register predates the manifest layer or registered a neutral code with no path at all.

Never grep the note bodies for a file name: the share-ready rules keep paths, folders and document titles out
of the prose, so a note can cover the material completely and still hold no string from the folder. A clean
body grep is not evidence of absence.

### Coverage and sourcing are two different answers

Give both, separately: **covered by subject** (some note explains this material) and **sourced from this exact
path** (a register or manifest points here). They diverge whenever the same folder exists in two places. State
the verdict first — "nothing was written from this path; all N items are covered by these three notes" — then
map item groups to notes, then name the items no note accounts for.

### The same folder in two places is not the same folder

Filename overlap proves the copies are one collection; bytes prove they are not one version. Intersect the two
name sets case-insensitively, then compare size and hash per file.

| Reading | What it means | What to say |
|---|---|---|
| names match, bytes match | the copies are identical | the note holds for this path |
| names match, bytes differ | different versions of the same workbooks or documents | the note's row, sheet and page counts describe the copy it measured |
| names missing on one side | one copy has since gained or lost files | the note cannot cover the additions |

A note written before the manifest layer carries no per-file hash, so which copy it measured is unprovable.
Report that as unprovable rather than guessing, and offer the two remedies by name: re-measure the given copy
against the existing notes and correct the figures that moved, or write one note with a full manifest so the
question stops recurring. Rank the drift (largest absolute byte delta first) so the owner sees which figures
are likely stale.

### Behaviour-only recall (the user remembers what it does, not its name)

"I think I built a skill that writes documentation for any repo" resolves badly if you search that sentence.
Derive 3–5 behaviour terms (the verb, the object, the output), then search in this order: capabilities
registry by description, agent cards by description, skills by `SKILL.md` description, artifacts shelf by
folder name, source shelf by a distinctive phrase. Expect the name to be different from the description — a
capability asked for as "a skill" is often an `AGENT.md` card, and sometimes only a spec document exists.

Report the mapping explicitly: "what you remember as <behaviour> is the agent `agent.<name>` at <path>, rung N".
A behaviour-only answer that ends at "no such skill" without the agent-card and registry checks is wrong twice
over — wrong result, and wrong form.

## Pitfalls

- **The session's skill index is a snapshot, and the CLI truncates names.** A skill can sit on disk while
  being absent from this session's loaded skill list, and `mitra skills list` clips the name column near
  19 characters (`training-quality-anal…`) so a grep for the full name returns nothing. Settle existence
  against the disk: `find "$HERMES_HOME/skills" -maxdepth 2 -name "<name>"`, then `skill_view(name)` —
  a successful view is the only proof the body parses.
- **"Already covered" needs a mechanism grep, not a name grep.** The estate umbrella often carries the
  capability inside a `references/` file while its 60-char description never uses the word: grep the live
  tree for the machinery (`ocr`, `marker-pdf`, the binary), and name the file you found when reporting the
  skip.
- **An agent is not a skill.** The estate's heavier capabilities live as `AGENT.md` cards under
  `40 MITRA/40 Agents`, registered as `agent.<name>`; `skills_list` and a skills-directory grep both return
  nothing for them. Check the registry and the agents directory before saying a capability does not exist.
- **Never walk the home directory unbounded.** A home-rooted name search at depth 8 traverses Dropbox and
  OneDrive placeholder trees plus `node_modules` and blew the 180 s foreground ceiling twice in a row. Use
  `search_files (target='files')` against a named root, or bound a shell walk with `-maxdepth 2`.
- **`$HERMES_HOME/skills` reports a Dropbox path as its `cwd`** when you `cd` into it — that is the junction,
  not a broken link. Do not chase it. The target path holds spaces and a leading `0.`, so quote it every
  time: `ls -1 "$(readlink -f "$HERMES_HOME/skills")"`. Unquoted, the shell splits it into `0.`,
  `AP`, `Persistent` … and `ls` reports "cannot access", which reads like a missing directory.
- **The current session sits at the top of any recent-sessions list.** Note its id and exclude it, or you will
  read your own turn back as the user's prior work.
- **Dispatched is not delivered.** A delegated run that ended after a few minutes with a handful of messages
  proves nothing; check the target folder for the named deliverables (package `SKILL.md`, `tests/`,
  `provenance/EVAL-LOG.jsonl`). An ended session row with `end_reason` null and a single-digit message count
  is an interrupted run, not a completed one.
- **Label the nearest neighbour honestly.** Two capabilities can cover adjacent ground while only one of them
  regenerates; say which is analysis-only so the user is not told a documentation need is met by an explainer.
- **Bound every walk of a synced tree** with `-maxdepth` or a `-path "*/.git" -prune`, or it hangs on cloud
  placeholders. `grep -rl` over a Dropbox root is the same walk with more cost: one content grep across two
  estate trees ran into the 180 s foreground ceiling and returned nothing. Ask an index that already exists
  instead — registers, `Final Notes/LEDGER.csv`, `find -name` on a named subfolder, or `search_files` with an
  explicit path — and say which roots went unsearched.

## Deliver on completion

The reply lists: the artefact paths found, each one's rung on the ladder, the roots searched and the roots
not searched, and one concrete next action (usually "run it once end to end"). If the next action is a build,
say plainly that nothing was found so a new build is warranted.
