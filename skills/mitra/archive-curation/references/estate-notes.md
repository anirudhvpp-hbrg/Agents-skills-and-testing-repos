# Estate notes relocated from MEMORY.md (2026-10-21)

These entries were always loaded before notes rewrite 1. They now load with this skill. Text is verbatim;
the always-loaded summary, where one exists, is named on each entry. Facts may be stale: check before acting.

## Former MEMORY.md #17 (summary now in: #shelf)

The curated shelf for important files is C:\Users\aniru\Dropbox\1. All Important Docs, with three primary folders: '1. Files by Format' (format bucket, then client/domain), '2. Notes and Knowledge' (INDEX, reports, CURATION-LOG.csv, Converted Markdown), and 'to delete' (junk moved, never deleted; MANIFEST.md explains each item).

## Former MEMORY.md #18 (summary now in: #shelf)

any2md (C:\Users\aniru\AppData\Local\Programs\any2md\bin\any2md.cmd) converts PDF/DOCX/PPTX/XLSX to high-quality slide-level Markdown, but corrupts its heap on some PDFs and kills the whole batch: drive it one file per subprocess with retries, or it silently skips most of a batch.

## Former MEMORY.md #30 (summary now in: #shelf)

Artifact organization engine: plugins/mitra/organize.py (fork) maintains C:\Users\aniru\Dropbox\Documents and Artifacts — themes 10 Client/<Client>/<Format>, 20 Learning, 30 AI, 40 Business, 50 Research, 60 Governance, 70 Ops, 80 Personal, 90 Archive, plus 00_Inbox and _REGISTRY (taxonomy.json, ledger.db, journal.jsonl, move-plans/). Commands: init/status/scan/plan/review/merge/apply/rollback; apply needs a plan, refuses sources outside Dropbox+Downloads, never overwrites, journals and can roll back.
