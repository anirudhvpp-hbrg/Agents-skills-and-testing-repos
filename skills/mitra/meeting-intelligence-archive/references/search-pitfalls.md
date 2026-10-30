# Searching the Meeting Intelligence archive

- Filenames contain spaces and em dashes. `grep -l ... | xargs grep ...` breaks on them (exit 123) and, with stderr hidden, looks like "no match". Use `grep -rl --include='*.md' -e A -e B normalized/2026/` or Python `os.walk`; never pipe filenames to xargs without `-print0`/`-0`.
- Search ALL months, not the month of the latest mention. Client discovery calls are often named "Multiple PwC <Practice> ... Programme" and sit weeks earlier (e.g. the IBT CC client call is September/260925), while later October files are only internal chases.
- Before telling the owner "the client never asked for X", open the client call itself and grep it; absence across internal calls is not evidence.
