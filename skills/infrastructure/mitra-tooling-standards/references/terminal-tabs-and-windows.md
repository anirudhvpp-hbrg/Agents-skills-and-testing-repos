# Opening tabs and windows, and proving it happened

For anything that has to appear as a **new terminal tab or window** on this host — a launcher that
restores sessions, a one-click shortcut, a batch of tabs running commands.

## The `wt` argument shape

`wt.exe` is a GUI app: it returns immediately and never prints. One call builds a whole window.

```sh
# one window (-w 0 = the most recent window, or a new one), one tab per command
wt -w 0 new-tab --title "<tab label>" -- <exe> <arg> <arg> \
       new-tab --title "<tab 2>"  -- <exe> <arg>
```

- **The first tab must be created explicitly** with `new-tab`; without it `wt` opens its default
  profile first and you get an extra unwanted shell.
- **`--` ends `wt`'s own option parsing** — everything after it is the command line for the tab.
  Without it, a `--flag` meant for the child is parsed by `wt` and rejected.
- **Build the argv as a Python list**, never as a shell string. Quoting survives, and an argument
  containing spaces reaches the child intact.
- **Add a recursion guard when the tab re-enters your own tool**: put a marker env var on the
  `Popen(..., env=...)` and make the tool exit early when it sees it.

## Windowless launch (no console flash)

`wscript.exe` + a two-line VBS is the reliable hidden launcher; `pythonw` still gets a console on some
paths, and `Start-Process -WindowStyle Hidden` on a console exe flashes one.

```vbs
Set sh = CreateObject("WScript.Shell")
sh.Run """C:\path\to\python.exe"" ""C:\path\to\script.py""", 0, False
```

`0` = hidden window, `False` = do not wait. Make a shortcut point at
`wscript.exe //nologo <that.vbs>` (`WScript.Shell.CreateShortcut(...).Save()`), and set
`WindowStyle = 7` so the launcher itself stays minimised.

## Proving a GUI launch without a screenshot

The launch call returns success whether or not anything appeared, so the proof must come from
inside the thing that was launched.

1. **Have the child write a file.** `cmd /c "echo ran > <scratch>\probe.txt"` as the tab's command,
   then poll for the file for ~10 s. A file that appears proves both that `wt` accepted the argv and
   that the tab executed it.
2. **Check the process, not the message.** `Get-Process <exe> | Select Id,StartTime` after the
   expected startup delay — a start time matching your launch is the evidence.
3. **Delete the probe file** and say what you proved in the report.

## Restoring MITRA sessions into tabs

A terminal restores its *layout* (`firstWindowPreference: persistedWindowLayout`) but each tab comes
back as a fresh shell — a browser restores the page, a terminal cannot. The conversation returns only
if the session id is resumed.

- **Read the store read-only**: `file:<path>?mode=ro`, falling back to `?immutable=1` when a WAL lock
  refuses, and never write to it while the CLI is live.
- **`mitra --resume <id> -z "<prompt>"`** is the cheapest end-to-end proof that resume works — one
  small turn, visible answer, no interactive pty to drive.
- **Pick sessions by recency, order them oldest-first** so tab order matches the order they were used;
  exclude `archived`/`hidden` and non-interactive sources (subagent, oneshot, telegram).
- **Concurrent tabs share one profile.** Each tab is a full agent on the same `HERMES_HOME`, and a
  second instance prints *"Another Mitra Hermes installation is using this profile"*. Eight tabs is
  eight agents over one `state.db` — default the tab count low, expose `--limit`, and say the caveat
  out loud rather than shipping it silently.
- **Do not autostart it.** Spawning N agent processes at login is the owner's decision; ship the
  shortcut and leave the trigger manual until asked.

Estate implementation: `C:\MITRA\tools\mitra_tabs\mitra_tabs.py` (launcher), `launch.vbs` (hidden
wrapper), shims `~/bin/mitra-tabs{,.cmd}`, plus a **MITRA** profile in Windows Terminal's
`profiles.list` so a single agent tab is one click. Editing that profile list goes through the
atomic-write rule in SKILL.md.
