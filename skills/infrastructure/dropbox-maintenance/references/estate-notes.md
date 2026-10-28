# Estate notes relocated from MEMORY.md (2026-10-21)

These entries were always loaded before notes rewrite 1. They now load with this skill. Text is verbatim;
the always-loaded summary, where one exists, is named on each entry. Facts may be stale: check before acting.

## Former MEMORY.md #7 (summary now in: #dropbox.hygiene)

Dropbox sync storms (clogs) are triggered by syncing __pycache__ folders, multi-GB .jsonl training files (which sync entirely on every append), and active SQLite .db-wal files.

## Former MEMORY.md #38 (summary now in: #dropbox.hygiene)

Dropbox sync root at ~/Dropbox holds 483k files; the client's indexer is the bottleneck, and only fewer entries fixes it. Structural reductions that need Anirudh's approval before they can be executed: the 27,840-file '1. Main Mitra Persistent MemLance.bak-20261019' duplicate, and selective sync for Downloads (73k), 1. My Applicaitons (48k), Systems (72k), LLMS History (24k). Moving files into a Pruning folder inside Dropbox does NOT reduce the count — the pruning area is deliberately outside the sync root.

## Former MEMORY.md #39 (summary now in: #dropbox.hygiene)

C:\MITRA\dropbox-backup is where build caches and retired trees are moved OUT of the Dropbox sync root instead of deleted: MemLance.bak-20261019 (27,840 entries) and node_modules-20261020\tree (42 node_modules trees, 79,097 files) with MANIFEST.txt mapping each original path for one-line restore. Dropbox went 504,322 -> 456,274 files on 2026-10-20; node_modules and .git must not live in the sync root.

## Former MEMORY.md #41 (summary now in: #dropbox.hygiene)

Dropbox diagnostic (2026-10-20, measured): 476,747 entries, 174 GB logical (96 GB hydrated / 78 GB placeholders), 310/2200 GB quota; 190,628 files inside .venv/node_modules/.git trees; 5,768 .jsonl = 64 GB; 37 GB duplicated by name+size. Report + CSVs in Dropbox\1. All Important Docs\2. Notes and Knowledge\Infrastructure Diagnostics\. DBAgent defects: placeholder counter always 0, wal_shm double-counts.
