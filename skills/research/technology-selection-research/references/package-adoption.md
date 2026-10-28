# Package adoption — whether to install a library at all

A library earns its place by a capability the *consuming process* lacks. Popularity, category
coverage and "it is on every top-10 list" are not evidence, and a catalog pasted into the thread is a
prompt to judge families, not a shopping list to fill.

## Order of work

1. **Name the consumer before naming a package.** Which process would import it: the live agent
   runtime, a shelled-out helper venv, a tool under the estate's own tools tree, or a port being
   written from scratch? The same library is a real capability in one and a wasted wheel in another.
2. **Inventory what the consumer already has.** Enumerate its site-packages and its base prefix, and
   probe one package that is certainly loaded to prove the probing method works. A recommendation
   built on a false "not installed" is worse than no recommendation — see skill mitra-tooling-standards,
   "Which interpreter is live".
3. **State the capability, not the convenience.** "In-process cosine and MMR so the turn can rank
   recall" is a capability. "Faster imports" is not, unless the number is measured.
4. **Test the family against the estate's own rulings** before proposing it: a store rejected for
   fragment storms, an orchestration framework that duplicates the loop, a design already declined in
   the thread. Re-proposing a declined thing costs credibility, not just a turn.
5. **Price the cost honestly.** Each addition multiplies across every runtime on every device, needs a
   licence record, and on a locked-down host may be reputation-blocked at import. Compiled wheels are a
   lottery; pure-Python wheels are not.

## Family decision table

| Family | Verdict | Durable reason |
|---|---|---|
| Numeric core (array/matrix maths) | Install | The loop cannot fuse or re-rank scores, or do cosine over embeddings, without leaving the process; a subprocess hop per turn is the actual cost. |
| Document I/O (spreadsheet, deck, docx, XML) | Install | The harness reasons over client deliverables; reading the file it is reasoning about should not be a tool round trip. |
| Reranker stack (onnxruntime + tokenizers + cross-encoder) | Conditional | Biggest retrieval-quality lever there is, but it is a model plus code, and needs a recall baseline before it can be shown to help. |
| ANN index (faiss-class) | Conditional | Only once vectors pass roughly a million at the working dimension and brute force is measurably slow; below that the exact scan is simpler and provably correct. |
| Orchestration frameworks (LangChain/CrewAI-class) | Decline | The harness *is* the orchestration layer — routing, context assembly, tool dispatch, subagents. A second one duplicates the identity rather than extending it. |
| Embeddable vector store writing many small files | Decline in a synced folder | Fragment count is what the sync client chokes on; a store that rewrites thousands of parts per run is a sync storm with extra steps. |
| Web/app frameworks for products we do not ship | Decline | The gateway already serves HTTP; a framework with no product behind it is maintenance with no user. |
| TUI and desktop chrome | Decline | Plain-text channel, short unbranded chrome; a widget library works against the standing preference. |
| Filesystem watchers | Decline | Scheduling plus a journal already cover it; a resident watcher is a new process to police. |
| Graph-database drivers | Decline | The graph is already SQLite shards; a server is a thing to keep alive for no measured gain. |
| Compiled extensions with no toolchain present | Decline | No Rust/compiler path, and freshly built wheels get reputation-blocked at import on a locked-down host. |
| Packaging/bundlers | Only when shipping to another machine | Not a harness capability. |
| Already-present infrastructure (validation, HTTP, templating, imaging) | Verify, never propose | Proposing an installed package reads as not having looked. |

## Reporting shape

Answer-first verdict, then three lists: **install** (ranked by capability unlocked, each with the one
thing it makes possible), **already present** (with the version, verified this session), **decline**
(each with its durable reason, one line). Close by naming what no package on the list fixes — the
estate's real constraints are usually elsewhere: dark corpus shards, no graded task set, a fragile
host. **Packages give the harness senses, not power**, and saying so prevents a wheel from being read
as progress.

## Pitfalls

- **Answering the catalog instead of the question.** A pasted list is a taxonomy, not a requirement;
  judge it against the consumer's gaps and say plainly that most of it is irrelevant.
- **Carrying the previous question's object.** A question about packages after a question about a repo
  is usually about the estate, not about the repo's port. Re-scope before answering.
- **Quoting an inventory from memory.** Package sets change with every install; re-run the enumeration.
- **Proposing an install without an approval step.** Adding several packages to a live runtime is a
  multi-item change: itemise, get the go, capture the env before and after so rollback is one command.
