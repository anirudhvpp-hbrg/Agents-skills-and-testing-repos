# Vendor verification — what to check, where, and the arithmetic that kills

Companion to `technology-selection-research`. Use when scoring a candidate; every row here is something that has changed a recommendation and would have been missed by reading a blog round-up.

## 1. The checklist per candidate

| Check | Where it lives | Query that surfaces it | Why it decides |
|---|---|---|---|
| Free-tier ceilings | vendor `pricing` / `limits` docs page | `<vendor> free tier limits <year>` | the cap that makes or breaks fit |
| Pause / idle policy | pricing page footnote, plan docs | `<vendor> pauses after inactivity free plan` | a paused DB answers nothing; unacceptable on a hot path |
| Read-only / overage behaviour | plan docs, FAQ | `<vendor> read-only above storage limit` | failing writes are silent until the user notices |
| Ownership / roadmap | vendor blog, changelog, press | `<vendor> acquired OR joining <other> 2026` | exit path, price direction, feature continuity |
| Engine identity | engineering blog, release notes | `<vendor> new engine <feature> support` | "supports X" usually means "the old engine supported X" |
| Feature compatibility | docs + the source of the call you make | `<vendor> <exact feature> extension experimental` | the drop-in claim dies here |
| Metering unit | pricing page billing-metrics table | `<vendor> rows read / dimensions / operations billed` | scan-heavy workloads are priced per row, not per query |
| Deprecation / removal notice | changelog, migration guide | `<vendor> free tier removed OR discontinued` | several free tiers have been withdrawn outright |
| Independent benchmark | public repo README with p50 tables | `<engine> benchmark compare github p50` | vendor numbers are configuration, not properties |
| Self-host escape | repo, docker images, licence | `<engine> self-host docker single binary licence` | the only real exit option |

## 2. Arithmetic templates

Do these on paper before writing the matrix; each one has ended a comparison that looked close.

**Row metering vs scan-heavy retrieval**

```
rows_per_query   = rows scanned per shard (or table) x shards touched
queries_per_day  = rows_quota_per_month / rows_per_query / 30
```

If `queries_per_day` is below the real usage, remote-only access to that plan is disqualified — and the fix is a local-read architecture (replica/sync), not a smaller plan.

**Vector quota vs row count**

```
max_vectors = stored_dimension_quota / dimensions_per_vector
```

Compare against the rows that actually need a vector, not the table's row count. Dimension quotas sit orders of magnitude away from what a corpus needs, so this check is usually a kill.

**Sharded design vs per-account caps**

```
needed_databases = number of shards (or corpora, or tenants)
needed_size      = largest shard (per-database cap) AND total (account cap)
```

Both the database count and the per-database size must clear; checking one is the common error.

**Sync bytes vs sync quota**

```
daily_delta      = WAL frames or changed pages per day
days_of_headroom = sync_quota_per_month / daily_delta
```

A replica bootstrap is a full copy; budget the first sync separately from steady-state frames.

**Latency budget**

```
round_trip_ms x queries_per_turn   vs   local_read_ms
```

If the round trip is two to three orders of magnitude above a local read, no free tier is worth it for a per-turn path; only replicas or self-hosting survive.

## 3. Signals that change the answer

- **Acquisition / merger.** Two "independent" candidates become one vendor; the hedge disappears. Check before recommending either.
- **Engine rewrite.** A compatibility claim from last year may describe the previous engine. Ask which engine the plan runs and read that engine's feature list.
- **Free tier removal.** "Free forever" pages get rewritten; a plan can move to trial-only without an announcement anyone sees.
- **Limit change.** Per-database size and database-count caps move independently of price.
- **Feature moved behind an experimental flag.** The feature still exists but not on the plan the user would buy.

## 4. Independence discipline

- Vendor benchmarks answer "what did we configure?", not "what will the user get?". Cite the configuration or mark the figure unverified.
- A single independent probe beats several vendor pages, but read its caveats: sample size, region, one-run rows and superseded runs are stated there and all change the ranking.
- Where no measurement exists, say so and write the test that would produce one. Never convert a design intention into a measured claim.

## 5. What to hand the user, per surviving option

The free ceiling, the metering unit, the two jobs it fails, hours to migrate, hours to exit, and one command or test that falsifies the fit. Anything less becomes a preference dressed as analysis.
