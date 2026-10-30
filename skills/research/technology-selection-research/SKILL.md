---
name: technology-selection-research
description: "Use when choosing a tool, vendor, stack or host."
version: 1.0.0
author: Mitra Hermes
license: MIT
platforms: [windows, macos, linux]
metadata:
  mitra:
    tags: [research, architecture, vendor-selection, cost, free-tier, comparison]
  hermes:
    tags: [Research, Architecture, Selection, Pricing, Comparison, Decision]
    category: research
    related_skills: [grounded-citations, mitra-memory-store, mathematical-reasoning]
---

# Technology selection — measured options landscape

## When to Use

- "Is there another way to store/host/sync X? Such as A or other free alternatives?"
- "Which database / framework / model / tool should I use for this?"
- "What are my options if I don't want to pay for A?"
- Any stack, hosting, vendor or library decision where the answer will cost money, effort or a migration.
- "Should we install package X?" — the consuming process and its existing inventory decide it, not the
  library's reputation; procedure and the family decision table live in `references/package-adoption.md`.

Not this skill: citation mechanics — the source ledger and Sources block live in `grounded-citations`, which you still use to register what you read. This skill owns the *decision procedure*: what to measure first, how far to sweep, what kills an option, and how to deliver it.

## Standing rules (apply to every instance)

1. **Breadth is the deliverable, not a shortlist.** When the user asks for "alternatives", four options in three families is not an answer — it reads as a quick guess. Sweep every architecture family (managed, self-hosted, file-transport, free-tier VM, unified engine, framework-that-implies-a-store) and carry 12+ candidates, each with the number that decides it. A shortlist arrives only after the landscape.
2. **Measure the workload before scoring any vendor.** A comparison run without the artefact's real size, row count, feature dependencies and latency budget produces advice that dies on arithmetic the user can do in his head. Measure first, then compare — the measurement usually reframes the question.
3. **Every option gets a fit or a kill with a published number.** "Consider X, it's popular" is not a finding. "X free allows N; you need M; that is the kill" is.
4. **Re-read every ceiling at answer time.** Free tiers, storage caps and pause policies change monthly and several named free tiers have been removed outright. Never quote a quota from memory or from a blog — read the vendor's own pricing/limits page in this session.
5. **Check ownership and engine direction before recommending.** An acquisition, a rewrite or a deprecation changes the exit path and often drops the exact feature the workload depends on. Search the vendor's blog/changelog, not just its pricing page.
6. **The compatibility decider is the feature, not the category.** Two products can both say "SQLite" or "Postgres" and differ on the one thing the workload needs (a specific index, a virtual-table extension, interactive transactions, batch-only writes). Confirm the feature in the vendor's engineering post or docs before calling anything a drop-in.
7. **Do the metering arithmetic.** Row-metered quotas, dimension quotas and database-count quotas are where scan-heavy or sharded designs die. Multiply before you recommend.
8. **Never re-propose what the user already declined in the thread.** If it is genuinely the right answer, say once why and what constraint it would have to clear, then drop it and move on.
9. **Separate verified from unverified, in writing.** A table with a "not verified" column is trusted; a smooth table is not. Name what you did not check and what would settle it.
10. **Deliver two artefacts.** The full landscape goes to a file the user can keep; the chat reply is answer-first, compact, plain text (CLI). Do not paste the file into chat.
11. **A feasibility question gets the arithmetic first.** When the ask is "is X even possible", the first line says possible or impossible and the one number that decides it — installed size, peak RAM, licence class, gate. Then the options that survive it. Hedged prose around a hard budget reads as a refusal, and the deciding number is the answer the user is actually asking for.

## Procedure

### 0. When the candidate is a repo or a research drop

"Will absorbing X make this more capable?" is a selection decision with the same
standard as a vendor one: verified from the source, with a number, and with a named
blocker. Judge the artefact, not its announcement.

Open-weight model repos (Hugging Face and mirrors) need their own checklist: gate and licence
class before capability, whether the tree carries weights at all, and one cheap load-and-run probe
instead of a multi-gigabyte pull — procedure and the traps in
`references/open-weight-model-vetting.md`.

```bash
# metadata decides whether it can be adopted at all
curl -sS -H "Accept: application/vnd.github+json" https://api.github.com/repos/<org>/<repo> \
 | python -c "import json,sys;d=json.load(sys.stdin);print({k:d.get(k) for k in ['created_at','pushed_at','stargazers_count','forks_count','open_issues_count','license','size','archived']})"
# size rollup by top directory before cloning: assets are often most of the bytes
curl -sS "https://api.github.com/repos/<org>/<repo>/git/trees/main?recursive=1" > tree.json
```

Then clone `--depth 1` and characterise it from the module docstrings rather than
by reading the tree: `ast.get_docstring` plus top-level function/class names plus
line counts per file prints an architecture in one screen, and it is what tells you
which modules are the method and which are scaffolding.

Read the claim in the authors' own abstract (the arXiv abs page), never from a blog
that quotes it. Check every install requirement against the machine that would run
it. Check freshness — last push against creation date, open issues, releases — before
calling anything adoptable.

**Before asserting the estate lacks the capability, read the estate's own
implementation and enumerate the functions it actually has.** A gap claimed from
memory produces advice the user cannot act on; a gap shown against the real function
list is the finding.

Deliver as three lists, not one recommendation: what to take (ranked by power per
line), what to skip, and the blocker that decides whether the build is worth
starting. The blocker is usually not the code.

### 1. Measure the thing you are hosting

Never start with vendors. Start with the artefact, and make every number come from a command.

```bash
# size, file count, hot files
du -sm "<dir>"/* | sort -rn | head
find "<dir>" -name '*.db' -printf '%s\t%p\n' | sort -n          # native path form on Windows
# row counts and per-shard distribution, skipping FTS shadow tables
python - <<'EOF'
import sqlite3, glob, os
for p in glob.glob(root + r"\**\*.db", recursive=True):
    c = sqlite3.connect("file:%s?mode=ro" % p.replace("\\", "/"), uri=True)
    tabs = [r[0] for r in c.execute("select name from sqlite_master where type='table'")]
    n = sum(c.execute('select count(*) from "%s"' % t).fetchone()[0]
            for t in tabs if not t.startswith("sqlite_") and "_fts" not in t)
EOF
# operational properties that decide architecture, not just size
pragma journal_mode; pragma page_size;
```

Record: total size, object count, largest objects, hot-path latency budget, growth per month, and which features the code actually depends on (grep the implementation for the calls that would break on another engine).

### 2. Turn the question into jobs

Write the 5–8 jobs the system must do before looking at candidates — for a store, roughly: canonical home, hot-path query, multi-writer convergence, durability/point-in-time restore, privacy/jurisdiction, cost ceiling at 3x growth, hours-to-exit. Then score every candidate on each job with `++ / + / ~ / –`. This is what stops a vendor that wins on price from being recommended for a job it fails. It also exposes that most products solve one or two jobs, which is the real finding.

### 3. Sweep wide, in parallel, cheaply

One `web_search` per product is the wrong shape: it grows linearly and floods context. One query per *capability* is right, executed concurrently, with the output filtered in code.

```python
from hermes_tools import web_search
from concurrent.futures import ThreadPoolExecutor
import json, re

Q = {  # ~25-35 entries: one per candidate/family/limit question
  "vendor_pricing":      "<vendor> free tier limits 2026 storage pause read-only",
  "vendor_acquisition":  "<vendor> acquired OR joining <other> 2026 roadmap",
  "feature_compat":      "<vendor> <exact feature> support extension virtual table",
  "selfhost":            "<engine> self-host docker free single binary",
  "independent_bench":   "<engine> benchmark p50 comparison github",
}

def go(kv):
    k, q = kv
    r = web_search(q, limit=3)
    return k, [{"t": w["title"][:80], "d": re.sub(r"\s+", " ", w["description"])[:220], "u": w["url"]}
                for w in r.get("data", {}).get("web", [])[:3]]

with ThreadPoolExecutor(max_workers=12) as ex:
    out = dict(ex.map(go, Q.items()))
json.dump(out, open(r"<scratch>\sweep.json", "w"), indent=1)
for k in Q:
    print(f"### {k}")
    for it in out[k][:2]:
        print("  ", it["t"], "::", it["d"][:190])
```

30 queries run in ~25 s and print ~2 lines each. Dump the full JSON to scratch so a second pass can pull a URL you skipped without re-searching.

### 4. Extract exact numbers from primary pages

Shortlist 4–6 authoritative URLs (pricing, limits, changelog, engineering blog, one independent benchmark) and pull them in one call, then regex the text for the specific figure instead of reading whole pages into context.

```python
r = web_extract(urls, char_limit=60000)
t = {x["url"]: (x.get("content") or "") for x in r["results"]}
for pat in [r"Maximum database size", r"OCPU hours", r"rows read", r"paus(ed|ing)"]:
    m = re.search(pat, t[u], re.I | re.S)
    print(pat, "->", re.sub(r"\s+", " ", t[u][max(0, m.start()-200):m.start()+300]) if m else "none")
```

### 5. Prefer one independent benchmark over ten vendor pages

Look for a public repo whose README carries measured p50 tables across the same candidates (`<candidate> benchmark github compare`). Vendor numbers flatter themselves; an independent probe's latency, recall and quota tables settle arguments the pricing pages cannot. Read its caveats too — a recall figure is a property of the index arguments chosen, not of the engine.

### 6. Score, kill, and write

Build the matrix from §2, then the kill table: each rejected option with the single published number that rejects it. A kill with a number ends the argument; a kill with an adjective restarts it next session.

### 7. Deliver

- **File:** `<curated tree>/<topic>-landscape.md` — measured baseline, the job frame, the matrix, four families in prose, kills, 2–3 end-to-end architectures with effort/failure mode, a runnable test plan with pass criteria, and a sources + not-verified section. `Dropbox\Documents and Artifacts\50 Research and Reference\` is the default home for a research note of this kind.
- **Chat:** verdict line first, then the findings that changed the answer (with numbers), then what survived and what was killed, then the recommendation, then what is unverified, then one offer to run the first test. Plain text, no headers, no tables in CLI.

## Pitfalls

- **Answering a "what are my alternatives" question with a ranked shortlist.** It invites "be more thorough" and costs a round trip. Sweep first, rank second.
- **Quoting a free tier from memory or from a search snippet.** Tiers move and some are removed outright; the vendor's limits page is the only source, read in-session.
- **Missing that the vendor was acquired or rewrote its engine.** The exit path and often a load-bearing feature change with it. Add an explicit ownership/roadmap query to every sweep.
- **Billing-model blindness.** A workload that scans N rows per query does not survive a plan that meters rows per month; work out rows-per-query x queries-per-month against the quota before naming the plan.
- **Unit-blindness on vector quotas.** Stored-dimension quotas are not vector counts — divide by the dimension and compare against real row counts before declaring a fit.
- **Assuming sharded designs fit.** A design with N databases meets per-account database caps and per-database size caps; both must clear, not one.
- **Calling something a "drop-in" without testing the feature.** Write a pass/fail test for the exact call the code makes, and say the migration is conditional until it passes.
- **Presenting a vendor's benchmark as neutral.** Its recall/latency figures depend on the configuration the vendor chose; cite the configuration or mark the figure `[unverified for your data]`.
- **Recommending a migration you cannot undo.** Every plan needs the exit step (restore from the canonical text, or copy the file out) written next to it.
- **Evaluating a repo by its README and star count.** Stars date the hype; the
  install requirements, last push, open-issue count and licence decide whether it can
  run here at all. A repo that cannot execute on this estate is a reading assignment,
  and saying so is part of the answer.
- **Asserting a gap in the estate from memory.** Enumerate the local implementation's
  functions first, then say what is missing; otherwise the "gap" may already be
  filled and the recommendation is unusable.
- **Letting the file substitute for the answer.** If the chat reply says "see the file", the user has to open it; the verdict and the kills belong in the reply.

## Verification

Before sending: does every row of the matrix carry a number or a job verdict, does every kill cite a published limit, is each figure tagged verified or unverified, and is there at least one test the user can run to overturn the recommendation?
