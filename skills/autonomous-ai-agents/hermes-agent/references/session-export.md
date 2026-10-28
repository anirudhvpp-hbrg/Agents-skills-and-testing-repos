# Session export — where files land, and what "all sessions" really covers

Use when asked to export session transcripts (markdown / jsonl / html) or to change where they are
saved. Two separate traps: the destination is not a config key, and the bulk export is not "every
session".

## 1. The default destination is a path, not a setting

`hermes sessions export --format md|qmd` writes one file per session to `$HERMES_HOME/session-exports`
when no OUTPUT is given. There is **no config key** for it — `config_defaults.py` has none, so
`config set` and grepping config.yaml for `export` find nothing. Do not tell the user it is
configurable that way.

To make a required directory the standing default, point that path at it with a directory junction
(no admin needed, survives Hermes updates because the default path itself is unchanged):

```
powershell -NoProfile -Command "New-Item -ItemType Junction -Path '<HERMES_HOME>\\session-exports' -Target '<target dir>'"
```

`cmd //c mklink /J` from git-bash opens an interactive cmd instead of creating the link — use the
PowerShell form. Verify with `Get-Item <path> -Force | Select LinkType,Target` (expect `Junction`
and the target path), and then list the **real target** path to confirm the files are there.

## 2. The OUTPUT argument is positional

`hermes sessions export --output <dir>` fails with `unrecognized arguments: --output` — the
destination is the trailing positional argument. For md/qmd it is a directory (one file per
session); jsonl/html/trace accept a file path or a directory ending in a separator.

## 3. Bulk export is not "all sessions"

Bare `sessions export` refuses (`Refusing bulk export without a filter`), and with a filter it
exports its **prune-candidate** set, not every row in `state.db`. `--min-messages 0` does not widen
it: a store with 25 sessions and 1600 message rows can yield 4 candidates. Confirm the number with
`--dry-run` before quoting it, and to export everything loop the ids:

```
for sid in $(sqlite3 "$HERMES_HOME/state.db" "SELECT id FROM sessions"); do
  "$PY" -m hermes_cli.main sessions export --format md --force --session-id "$sid" "<target dir>"
done
```

Useful `sessions` columns: `id`, `source`, `message_count`, `title`, `archived`, `hidden` — there is
no `created_at`, and selecting it errors out of the whole script.

## 4. Verify what the manifest records, not just that files exist

Every export appends to `<target dir>/manifest.jsonl` with a `path` field. Through a junction the
files are in the right place while the recorded `path` can still be the local
`$HERMES_HOME/session-exports/...` form — which is exactly what the user sees if they open the
manifest, and it reads as "saved in the wrong place". When the requirement is an exact location,
re-run with that directory as the explicit positional OUTPUT so the manifest matches, then quote a
couple of real filenames and the recorded path back. Do not claim success from the exporter's
summary line alone.

Expect exported `.md` files to sit beside the store's own artifacts when the target is a sharded
memory directory (e.g. `sessions/2026.db`): say so, and offer a subdirectory if they want the two
separated.
