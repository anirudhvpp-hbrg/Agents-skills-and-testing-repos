# Estate state surfaces

Each surface is a **two-sided comparison**. Reading one side gives inventory; only the comparison gives
backlog. Run them in this order: the first three usually hold the real items.

## 1. Git working state (highest signal)

Work that exists on one disk and nowhere else is the most dangerous open item on any single-owner estate,
and it is invisible to every connector.

```bash
cd "C:/Users/aniru/Documents/MitraHermes/hermes-fork"
git rev-parse --abbrev-ref HEAD
git fetch --quiet origin
git rev-list --left-right --count origin/main...HEAD   # left=behind, right=ahead
git log origin/main..HEAD --format="%h %ad %s" --date=short
git status --porcelain
git stash list
```

- Nonzero right column = unpushed commits. Any line from `status --porcelain` = uncommitted edits. Any stash
  entry = parked work. Each is an item with the age of its date.
- Check `git status --porcelain | wc -l` first if you only need the count, then list names to characterise it.

## 2. Remote repo inventory

```
mcp__github__search_repositories  query="user:<login>"
mcp__github__list_issues          owner repo state=OPEN  (repeat with CLOSED)
mcp__github__list_pull_requests   owner repo state=all
mcp__github__list_branches        owner repo
mcp__github__list_commits         owner repo perPage=1
```

Read: repos with one commit and no later activity are closable; two long-lived branches holding the same
content (`main` + `master`) are a closable duplicate; zero issues and zero PRs everywhere means the tracker
is unused - report that as a fact, never as health. Pass `fields` to keep responses small; only use values
from the tool's own enum.

## 3. Scheduled jobs

```
cronjob_manage action=list
```

Flag: `enabled: false` / `state: paused` (with `paused_at` for the age), `last_status` not `ok`, and
`next_run_at` in the past with `gateway_running: false`. Then read what the job's script targets before
proposing anything - a paused job aimed at a retired store is a removal, not a resume.

## 4. Proposal and decision queues (the owner-gated backlog)

```bash
find "C:/Users/aniru/Dropbox" "C:/MITRA" -maxdepth 6 -type f \
  \( -iname "*PROPOSAL*" -o -iname "*BACKLOG*" -o -iname "*PENDING*" -o -iname "*REFINEMENTS*" \) \
  -newermt "<window start, YYYY-MM-DD>"
```

Known queues:

| Queue | Holds | Close by |
|---|---|---|
| Brain Spec `PROPOSALS.md` (A10, under `1. All Important Docs/2. Notes and Knowledge/Infrastructure Diagnostics/`) | memory-protocol changes: new card, split, merge, supersede, reclassify, schema, data repair | owner disposition per row (`open` / `accepted` / `rejected`) |
| Notes `Support Folders/index/REFINEMENTS.md` | `skill_review.py` proposals (gates, metrics, retrofit) | owner decision; nothing applies itself |
| `evolve` ledger `C:/MITRA/evolve/ledger/outcomes.jsonl` | outcome labels; `kind: annotation` rows mark a label the owner still owes | owner's own label |

Read the disposition column row by row and count by kind, so the reply can say "three need a yes/no, four
need schema work, one needs an hour of your time" instead of "ten open".

## 5. Storage and shelf contracts

```bash
cd "C:/Users/aniru/Dropbox/1. All Important Docs" && ls -1
find "<junk folder>" -type f | wc -l
```

Compare against the shelf `README.md`, which states its own shape. Extra entries at the root, an empty junk
folder whose README still claims hundreds of MB, and unclassified recovered folders are each separate items.
A zero count closes a purge item and invalidates the sentence - report both.

## 6. Recall / corpus health

The brain's shard registry (`index.db` at `C:/MITRA/brain`) is the authority: a shard on disk but absent
from the index is invisible to recall, which is open work even though nothing looks broken. Compare shard
files under `core/`, `enterprise/`, `sessions/`, `chunks/`, `graph/` against the registry rows.

## 7. Connector reachability only

`who_am_i` on Dropbox, `get_me` on GitHub, one list call on any other server. This proves auth and account
binding; it never proves the backlog is empty. Dropbox in particular has no queue semantics - its file state
comes from the local synced tree, not from the connector.

## Surfaces with no backlog

Browser and reverse-engineering servers are stateless per call; they carry no queue and cannot hold a pending
item. Say so in one line rather than implying you triaged them.
