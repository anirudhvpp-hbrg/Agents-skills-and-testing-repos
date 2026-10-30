# Connectors and environment (Windows, Mitra runtime)

Environment-specific commands live here so SKILL.md stays portable. Paths and interpreter ids are the ones verified on 2026-10-30; recheck them if a command fails.

## Interpreters

| Need | Interpreter |
|---|---|
| Builder and tests (standard library only) | Any Python 3.10+. Verified with `C:\MITRA\venv313\Scripts\python.exe` (3.13) |
| Gmail helper (needs `googleapiclient`) | The managed gateway venv: `%USERPROFILE%\Documents\MitraData\MitraHermesAgent\installs\0dc12a911e98f369\environments\d7c583a9b5104af9bee43dea8d69b45f\venv\Scripts\python.exe` |

Set `PYTHONUTF8=1` for any script that prints non-ASCII text.

## Terminal quirks

- Foreground calls stop at about 180 seconds. Start long scans in the background with output to a file and read the file when the notification arrives.
- `$TMPDIR` resolves to `/tmp`, which a Windows Python cannot see. Use an explicit scratch path: `C:\Users\aniru\Documents\MitraData\MitraHermesAgent\cache\scratch`.
- A long heredoc with apostrophes can break the shell. Write the script to a file with the file-writing tool, then run it.
- A file-writing tool may refuse to overwrite a file it did not just read. Write to the data file and regenerate; do not edit generated HTML.

## Gmail

Check authentication first. A valid token may already exist, in which case no client-secret file is needed.

```
export HERMES_HOME="C:/Users/aniru/Documents/MitraData/MitraHermesAgent" PYTHONUTF8=1
PY="$HERMES_HOME/installs/0dc12a911e98f369/environments/d7c583a9b5104af9bee43dea8d69b45f/venv/Scripts/python.exe"
S="$HERMES_HOME/skills/productivity/google-workspace/scripts"
"$PY" "$S/setup.py" --check                                  # AUTHENTICATED means ready
"$PY" "$S/google_api.py" gmail search "topic after:2026/08/01" --max 40
"$PY" scripts/gmail_dump.py <outdir> <message-id> [...]       # bodies and attachments to a folder
```

Rules:
- Never print, save or echo a `client_secret`. If a client file arrives, describe it as client-id prefix, project and type with the secret redacted. Use it only if authentication does not already work, through `setup.py --client-secret`.
- The connector manager has no Google connector. The `google-workspace` skill is the route.
- The wrapper's `gmail get` may return an empty body for Outlook-originated mail. `gmail_dump.py` decodes the MIME parts itself.
- Attachments are not returned by `gmail get`. The helper downloads them (skipping `.ics`).
- Search several ways and merge by thread: topic with a date window, subject, sender or recipient. A search that misses a message is a gap to record, not a reason to say it does not exist.
- Messages can hold plaintext logins. State that they exist and where; never copy them.
- Dates in headers come in mixed zones. Convert before comparing.

## Local files and versions

- Hash every artifact (`md5sum`) and record size. A mailed file and a working-folder file are the same artifact only if size and hash match.
- Never call a file the current version without its date, size and hash.
- To read an HTML design, strip `style` and `script`, turn block closers into newlines, strip tags, unescape entities, and compare the text.
- A search across a large synced folder exceeds the terminal limit; run it in the background.

## Transcripts

- Auto-generated speaker labels are often wrong (every line one speaker at low confidence). Attribute content to "the room", not to a named person.
- Record truncated spans and unresolved speakers as known gaps.

## Rendering for a visual check

```
"C:\Program Files\Google\Chrome\Application\chrome.exe" --headless --disable-gpu --hide-scrollbars --window-size=1200,3600 --screenshot=<png> file:///<path with %20 for spaces>
```

or `python scripts/mitrapedia_build.py data/x.json -o <folder> --render-png <png>`. View the image, cropping regions to read small text. The script only produces the picture; it does not judge it.
