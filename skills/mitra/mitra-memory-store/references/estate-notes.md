# Estate notes relocated from MEMORY.md (2026-10-21)

These entries were always loaded before notes rewrite 1. They now load with this skill. Text is verbatim;
the always-loaded summary, where one exists, is named on each entry. Facts may be stale: check before acting.

## Former MEMORY.md #5 (summary now in: #brain.where)

Brain shard layout (live root now C:\MITRA\brain; the Dropbox Memory SQLite+Vec DB tree is an archive as of 2026-10-20). index.db holds the shard registry and a shard absent from it is invisible to recall; shards are core/{memories,decisions,skills}.db, enterprise/<client>.db, sessions/<YYYY>.db, chunks/<corpus>.db, graph/{entities,relations}.db. Every row carries memory_class (episodic|atomic|individual|enterprise|semantic|procedural|reflective|decision), subject, confidence, source_tier, ref. Override with MITRA_BRAIN_ROOT.

## Former MEMORY.md #9 (summary now in: #brain.storage)

Storage decision: sharded SQLite (one file per table/year/corpus) plus FTS5, with 256-d vectors as float32 blobs. Chosen over LanceDB (thousands of 2-3KB fragments caused Dropbox sync storms) and over one monolithic file (retrieval and writes both scale badly).

## Former MEMORY.md #33 (summary now in: none)

MitraSQL recall defaults (plugins/mitra/memory.py): RECALL_CHARS 75000, RECALL_ITEM_CHARS 900, RECALL_CANDIDATES 4000, SCAN_LIMIT 20000 per shard, PREFETCH_TABLES memories+decisions+enterprise; cosine runs batched in numpy (_cosines_batch). A 75k block fills with ~470-520 items in ~0.7 s warm. Provider init alone costs ~4 s, and the first query per shard stalls ~4 s (Dropbox-backed sqlite), which is what makes a cold memory_search take ~25 s.

## Former MEMORY.md #34 (summary now in: #brain.where, #brain.storage, #mcp)

The brain cutover ran 2026-10-20 20:40: live SQLite is now C:\MITRA\brain (MITRA_BRAIN_ROOT) and all .db/-wal/-shm were moved to Dropbox\0. AP Persistent AI Brain\Memory SQLite+Vec DB\_archive\sqlite-in-dropbox-20261020-2040 (58 files). The rebuild covers only core/{memories,decisions}+sessions (69,600 rows, vectors 17%->100%), so the 12 chunk shards (231,804 chunks), graph/enterprise shards are NOT at the new root and corpus/graph recall is dark until copied. The 15-min MITRA Brain MD Mirror task runs mirror.cmd without MITRA_BRAIN_ROOT, so it reads the empty Dropbox store and rewrites MANIFEST.md with 0 entries; the real mirror is C:\MITRA\brain\sessions\md. Storage alternatives evaluated and not yet chosen: Syzy (Linux/macOS only, pre-1.0, object-storage-backed), SQLSync (web-app-state prototype with its own coordinator), Box individual (10 GB free, 250 MB per-file cap, hosted MCP at mcp.box.com), Dropbox remote MCP is now CONNECTED (2026-10-20): mcp_servers.dropbox in the default profile, url https://mcp.dropbox.com/mcp, native OAuth 2.1 + DCR (client_id ydww2fwnzkxganl, tokens in %USERPROFILE%\Documents\MitraData\MitraHermesAgent\mcp-tokens\dropbox.json, 4h access token + refresh), 27 tools named mcp__dropbox__* (4 excluded per catalog manifest). Binds the PERSONAL account anirudhvparvatikar@gmail.com. Install: `mitra mcp install dropbox`; auth: `mitra mcp login dropbox --flow browser`. GitHub MCP is installed as mcp_servers.github; Dropbox is now the second write-capable server. Volumes: brain store 498 MB (31 MB Markdown mirror, 217 MB chunks), MITRA archive 43 GB — B2/R2 would hold it for ~$0.30-0.50/month.
