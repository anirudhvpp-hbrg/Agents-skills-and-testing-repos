# Estate notes relocated from MEMORY.md (2026-10-21)

These entries were always loaded before notes rewrite 1. They now load with this skill. Text is verbatim;
the always-loaded summary, where one exists, is named on each entry. Facts may be stale: check before acting.

## Former MEMORY.md #8 (summary now in: #brain.where)

Session export location is C:\Users\aniru\Dropbox\0. AP Persistent AI Brain\Memory SQLite+Vec DB\sessions — enforced by a directory junction at HERMES_HOME\session-exports pointing there, and exports must be run with the positional OUTPUT arg (there is no --output flag). The old MemLance 'Mitra Hermes Sessions Archive' path is retired.

## Former MEMORY.md #19 (summary now in: none)

omp session HTML exports store their transcript as a base64 JSON blob inside a <script> tag, so any HTML-to-text pass yields almost nothing; decode the largest base64 script block as JSON, read entries[].message, and render role/text to Markdown.
