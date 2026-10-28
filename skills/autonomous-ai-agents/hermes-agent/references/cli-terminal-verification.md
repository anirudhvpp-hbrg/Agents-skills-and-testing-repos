# Verifying a terminal-side CLI change

Applies when you change what the CLI does to the *terminal itself* — tab/window title, OSC
sequences, prompt submission, screen chrome — and have to prove it in a real terminal
rather than in unit tests. A passing unit test proves the string; only a PTY proves the
application actually emits it and a terminal actually receives it.

## What the tab should say

The title is read as a *label*, not as a sentence, so settle the text before building it:

- **The session name alone — no product name, no prefix.** A branding word costs a third of a
  short label and tells the user nothing he cannot see from the app he launched. The default
  renders the name verbatim; a template (`"{title} — {app}"`) is the only sanctioned way to put
  the app name back, and it is opt-in.
- **Three to four words.** Ask the title generator for 3-4 and clamp both model-written and
  derived titles to that limit, then clamp *again* at the render boundary — session names
  written before the rule existed are still long, and the tab must not inherit that.
- **Clamp after, never before, the guard that classifies the output.** An answer-shaped guard
  needs the model's full word count to tell a title from an answer; clamping first turns an
  answer into a plausible-looking four-word title and the guard never fires.
- **Untitled is a state, not a blank.** Before auto-titling lands, render one neutral
  placeholder (`new session`) — never the product name, and never an empty string, which
  hands the tab back to the shell's own text.

## The mechanism first

Terminal titles are one escape sequence: `ESC ] 0 ; <text> BEL` (OSC 0). Windows Terminal,
conhost with VT enabled, iTerm2, kitty, WezTerm, VS Code and the xterm family all rename on
it, and it draws nothing — safe to emit while prompt_toolkit owns the cursor, mid-render.

- Check the emulator will honour it before blaming the code: a Windows Terminal profile
  with `suppressApplicationTitle: true` (or a tab with a pinned title) discards app titles.
  The setting lives in `%LOCALAPPDATA%/Packages/Microsoft.WindowsTerminal_*/LocalState/settings.json`.
- Write the bytes with `os.write(1, seq.encode())`, never `print` / `sys.stdout.write`: under
  `patch_stdout` a Python-level write is buffered by `StdoutProxy` and the title lands a turn
  late (or never). Fall back to `sys.__stdout__` only if fd 1 is not writable.
- Gate on `os.isatty(1)` so `-q`/piped runs stay silent, and cache the last title written so
  an idle poll does not spam the sequence every frame.
- Sanitise before emitting: strip C0/C1/bidi/format characters from any user- or
  model-authored text. A session name containing `ESC ] 0 … BEL` would otherwise inject a
  terminal command.

## Where the CLI sets it

The tab needs a hook at every point the name can change, not one: session start (`run()`,
before the first paint), agent init, end of turn (where auto-titling lands), and the
status-bar title poll (which already re-reads the DB on a throttle). Config key
`display.terminal_title` (`true` / `false` / a `"{title} — {app}"` template); env opt-out for
scripts wrapping the CLI. Read merged defaults with
`from hermes_cli.config import load_config_readonly` before assuming a default exists.

## The ConPTY harness

`pywinpty` is the working way to get a real Windows pseudo-console from Python:

```python
from winpty import PtyProcess
proc = PtyProcess.spawn([exe, "--cli", *args], dimensions=(40, 130), cwd=home, env=env)
```

Then read the raw stream and look for `re.findall(r"\x1b\]0;([^\x07]*)\x07", buf)`. That
capture is the evidence: an OSC 0 sequence carrying the expected text, pulled off the
child's stdout, from the real binary — not a unit test of the formatter.

Pitfalls, each of which cost a hung run:

- **`PtyProcess.read()` blocks when the child is quiet.** A plain `while: read()` loop
  never reaches its own deadline and the call outlives the tool timeout. Always read in a
  daemon thread into a list and poll `"".join(chunks)` from the main loop with a hard
  `time.time() - started < N` exit.
- **On Windows ConPTY, `write("text\r")` types the text but does not submit.** Write the
  text, sleep ~1.5 s, then `write("\r")` as its own call; a second `\r` a few seconds later
  covers the case where the first arrives while the composer is still initialising.
- **Terminating the harness can leave orphan children** (`mitra.exe` / `python.exe`
  triads, since the console-script wrapper re-execs). After every run, list
  `Get-CimInstance Win32_Process -Filter "Name='mitra.exe'"` filtered to processes created
  after the run started and `Stop-Process -Id <pid> -Force` those. Never touch a triad older
  than the test window — those are the user's live tabs.
- **A ConPTY run is a real session.** It creates a `state.db` row, and any message you send
  spends a real model call and gets auto-titled. Keep the probe message trivial ("reply
  with the single word ok") and terminate promptly.

## Which process loaded which code

Before you promise the user the change is live, know which process is running it:

- **Each CLI tab is a new process** — it imports the working tree at launch, so an editable
  install picks up edits immediately, and tabs opened before the edit keep the old code
  until restarted.
- **The gateway imports once at start.** Changes to anything the gateway executes — title
  generation, turn assembly, memory providers — stay inert in the running gateway until it
  restarts, even though a fresh interpreter sees them. Say this instead of claiming the
  feature is live; the client-side clamp is often the only reason the user sees the new
  behaviour at all.
- For library-level changes, skip the PTY and call the function in a fresh interpreter
  (e.g. `generate_title(...)` directly). One real call is cheap and proves the new code, not
  the old module in memory.

## Reporting it

Give the mechanism, the measured capture, and the boundary: what the test proved, what it
could not (an already-running tab, a different emulator, the TUI surface), and the one-line
command that changes a live tab now (`$Host.UI.RawUI.WindowTitle = "…"` in PowerShell).
