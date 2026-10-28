# Where the shards live — hosting, sync and backup options

Companion to `mitra-memory-store`. Use when the user asks where to keep the brain, how to reach it from other devices, or how to back it up. Score candidates with the procedure in `technology-selection-research`; this file carries the results already worked out for this store.

## 1. Baseline to re-measure before every comparison

The figures below were measured on this store on 2026-10-20; re-run `scripts/brain_report.py` rather than quoting them.

| Property | Measured then | Why it decides the answer |
|---|---|---|
| Sharded SQLite, excluding `_archive` | 291 MB over 21 files, 224,144 rows | the free-tier arithmetic is done against these, not against "a lot" |
| Largest shards | `chunks/meetings-ctx` 69 MB, `core/memories` 50.7 MB / 69,599 rows | per-database caps bind on the largest shard |
| Graph | `graph/relations` 72,898 rows | a separate store family if it ever moves |
| Canonical Markdown mirror | 30.8 MB in 50 part files | **this, not the 291 MB, is what must never be lost** |
| Vectors | 256-d float32, regenerated deterministically from text | never back up vectors or indexes; back up text |
| Journal mode | 19 of 20 shards WAL, 1 `delete` | the sync-storm mechanism lives here |

Two conclusions that survive any vendor change: the recoverable payload is ~31 MB of text, and a live WAL database must never sit inside a consumer file-sync client.

## 2. What each family actually solves

Score on the seven jobs (canonical home, hot-path query, multi-writer convergence, durability/PITR, privacy, cost at 3x, hours-to-exit). No single product covers them; pick per layer instead of buying one answer.

| Family | Examples | Solves | Fails |
|---|---|---|---|
| File transport, no rewrite | Litestream → object storage; restic (age-encrypted) → object storage; git repo of the Markdown mirror; Syncthing as a Dropbox replacement | durability, PITR, restore, exit | multi-writer convergence |
| SQLite behind a network protocol | libSQL server (self-host, MIT); managed libSQL; SQLite Cloud; D1; rqlite/dqlite; PocketBase | hot-path query, convergence | vendor dialect drift; row metering |
| Postgres | managed Postgres free tiers; self-hosted Postgres + pgvector | query quality, convergence | round-trip latency on a per-turn path; storage ceiling |
| Unified engine | SurrealDB (HNSW + BM25 + native graph in one binary); DuckDB + `fts` + `vss`; Dolt for the graph shard | one engine for four data shapes | a rewrite of the provider and every query |
| Real-but-free server | a free-tier ARM VM (block storage + large egress allowance, free for the life of the account) running libSQL or Postgres | every job, at the cost of patching and TLS | you own the uptime; free-tier capacity varies by region |
| Memory frameworks | Letta, mem0 (OSS), Graphiti, Cognee, Khoj, Reor | they answer "how does an agent remember" | they replace the provider, not the store; several want Postgres/Neo4j they do not bring |

## 3. Kills worth remembering (re-verify the number, keep the shape)

- **Per-account database caps.** A sharded store is N databases; a plan allowing ten cannot hold twenty-one regardless of size.
- **Per-database size caps** that sit below the largest shard.
- **Stored-dimension quotas.** Divide the quota by the vector dimension; against a six-figure row count this is usually a kill by two orders of magnitude.
- **Row-metered plans.** Recall scans tens of thousands of rows per query; work out queries-per-month against the quota before proposing remote-only access.
- **Pause-on-idle and read-only-on-overage.** Both are silent failures on a hot path; a daily cron ping mitigates the first but does not fix the second.
- **Vendors whose free tier was withdrawn** — a product can be free in every round-up article and trial-only on its own pricing page.
- **Managed engines that dropped the extension you depend on** — extension loading and FTS are exactly the kind of feature an engine rewrite leaves behind. Test `CREATE VIRTUAL TABLE … USING fts5` and one `MATCH` query against the engine the plan actually runs, not the one in the docs headline.

## 4. Three architectures that hold up

**A. Markdown-canonical, SQLite as cache.** Mirror to git; rebuild locally (deterministic vectors make this cheap); nightly restic snapshot of the shards to object storage; Litestream streaming the WAL to the same bucket. No code change, reversible in an afternoon, one writer at a time by convention.

**B. Own server, no VPN.** A free-tier ARM VM running the SQLite server yourself, reached over plain HTTPS with a real certificate. Keeps the dialect and the extension; replaces both the file-sync daemon and any VPN. Cost is patching, TLS renewal, and a rebuild runbook in case the free tier reclaims idle capacity.

**C. Split by shard family.** Move only `core/*` and `graph/*` to a managed Postgres with `pgvector` (they fit the small free tiers with room), leave `chunks/*` local, and fan recall out: local chunk scan plus one vector query. Highest retrieval quality, highest effort, and it requires rewriting the retrieval layer.

Do not propose a route the user has already declined in the thread; if a declined route is genuinely correct, state the constraint it must clear once and drop it.

## 5. Test plan before committing

| Test | PASS means |
|---|---|
| Litestream round trip on a copy of the largest shard | `pragma integrity_check` ok, row count identical, one recall query returns the same top-k |
| FTS probe on the candidate engine (both engines if the vendor runs two) | `MATCH` returns rows; a failure means the dialect move is a rewrite |
| Rebuild from the Markdown mirror into a scratch dir | row counts and vector coverage reproduce in seconds, and one live search works |
| Encrypted snapshot + a second incremental one | first upload time, dedupe ratio, restore time all recorded |
| Latency probe: local file vs replica vs remote | warm recall within budget; state the numbers, not "acceptable" |

Never migrate into the live root — build, verify, then swap with the gateway stopped.

## 6. The third axis: how AI clients reach it

Durability and cost are the first two axes; reachability is the third, and it decides whether an AI
product can use the store at all. The rule that keeps this simple: **MCP is a property of a server,
not of the sync tool.** Any folder on the machine the agent runs on is reachable through a filesystem
MCP server, whatever put the bytes there. A cloud store, by contrast, needs a hosted MCP endpoint or
an API-wrapping server you maintain.

| Store | First-party AI connectivity | Writes from an agent? | Order-of-magnitude cost |
|---|---|---|---|
| Dropbox | Remote MCP server (beta) reaching ChatGPT web/Codex, Cursor, Claude web; a first-party connector already used by this estate | read/search; uploads go through the connector, which cannot always overwrite | Plus ~$9.99/mo for 2 TB; Standard ~$15/user/mo; Advanced ~$24/user/mo |
| Git / GitHub | Official GitHub MCP server (already installed here) plus `gh` | **yes** — commit, branch, PR | free for private repos; 50 MiB warn / 100 MB per-file block; keep the repo under ~10 GB |
| Syncthing | none, by design | n/a (local files only) | free |
| Backblaze B2 | none; S3-compatible API + rclone | via a wrapper you write | ~$6.95/TB/mo, free egress to 3x stored |
| Cloudflare R2 | none; S3-compatible API + rclone | via a wrapper you write | ~$0.015/GB-mo, 10 GB free, no egress fees |

Re-check every price and the beta label before quoting them; the vendor page moves faster than the
store does.

Two conclusions for this store specifically:

- **Capacity is not the problem; the archive is.** The shards plus the Markdown mirror are a few
  hundred megabytes, which is noise at any vendor. The multi-gigabyte document archive is what makes
  the storage line real: tens of GB on B2 or R2 costs cents per month, against $10-24 per user per
  month for a full Dropbox plan.
- **Do not ask one vendor to be all three.** Git as system of record (history, write access, exit),
  Dropbox or a filesystem MCP as the read/delivery surface AI clients point at, object storage for
  bulk and snapshots. The roles are separate and each is cheap on its own.

Pitfall: a reachability argument is not permission. If the estate's rule is that client material stays
local, a hosted MCP or a bucket is the wrong answer however good the connector is — state the rule
back before proposing the route.
