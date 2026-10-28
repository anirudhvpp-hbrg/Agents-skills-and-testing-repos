# Lag and responsiveness: interpreting the numbers

Companion to `## Lag and responsiveness` in SKILL.md. `scripts/lag_probe.ps1` produces these
sections; this file says what each reading rules in and out, and what to do when the machine comes
back clean.

## Reading the ladder

| Reading | Healthy | Suspicious | What it means |
| --- | --- | --- | --- |
| WM_NULL round trip per window | <1 ms | >50 ms average, >400 ms max | That window's UI thread is blocked. Everything else answering in 0.1 ms exonerates the compositor. |
| One process's CPU | a few % of all cores | 1-2 cores sustained on an idle desktop | Something is looping. On an idle desktop the shell should be near zero. |
| Disk queue length | 0-1 | sustained >2 | The disk is the constraint; more threads will not help and may thrash. |
| Disk sec/Transfer | <20 ms spinning, <1 ms SSD | 100 ms+ | Media trouble, USB renegotiation, or a dying drive. |
| Processor Queue Length | 0-1 | >4 sustained | Runnable threads waiting for CPU: real saturation, not latency. |
| % Processor Performance | 120-180 under load | sustained <95 | Power or thermal limit. Turbo is working when above 100. |
| Commit used vs physical | below physical | above physical | Paging. Free RAM can still look fine from standby cache. |
| Pool paged / nonpaged | 200-500 MB each | ~1 GB each | Kernel handle or driver leak; it grows and never returns. |
| Explorer handles / threads | ~2-3k / ~120 | 14k / 400+ | The shell process has leaked over hours of uptime. |

Queue length 0 while progress crawls is the single most useful non-finding: it rules the disk out
and points at per-item latency - a remote fetch, a cloud placeholder recall, network round trips,
or per-file overhead. Do not answer that with more parallelism.

## When the machine comes back clean

If every window answers in about a millisecond, commit is under physical, queues are 0, the CPU is
boosting, and the user still says it lags, the lateness is in the path between their keystroke and
the thing they are reading - typically the agent's own turn, or the terminal rendering it.

Measure the turn, not the host:

- A turn's wall time is round trips x seconds per call. Report both, never just the total; a 2.4x
  rise in calls per turn and a 1.5x rise in per-call latency compound to 3.6x, and only one of those
  is fixable by trimming context.
- Round trips and total turn time come from the gateway log:
  `grep "response ready" gateway.log* | sed -E 's/.*time=([0-9.]+)s api_calls=([0-9]+).*/\1 \2/'`,
  then average per day. `time / api_calls` is seconds per call.
- Context carried per call comes from the session ledger in `state.db`:
  `(input_tokens + cache_read_tokens) / api_call_count` per session. This is the number that
  explains a slow per-call latency, and it is often 100k+ tokens even when the visible conversation
  looks short.
- Per-day aggregates of those two, plus tool-error counts from `errors.log`, separate "the provider
  got slower" from "each turn now needs twice the round trips". Provider 5xx rates are a separate
  series - check them before blaming the provider, because they frequently go *down* while turns
  get slower.

## Shell churn

Explorer burning a core and thousands of file reads per second is real, and it is usually episodic:
the churn tracks what its tabs are showing. The feeders are large trees (tens of thousands of
entries), folders inside a sync root that is being written to (every write invalidates the view and
re-queries the sync provider's shell extension per item), and thumbnail or icon regeneration.

Confirm before naming it: sample twice; check whether all icon caches were rewritten recently;
enumerate the open locations with `Shell.Application` (`$shell.Windows() | % { $_.LocationURL }`) to
see what the tabs actually point at; and check the size of those trees. A shell at 14k handles with
small folders open is a leak that a restart clears; a shell looping over a 26k-entry folder on a
spinning USB disk will come back after the restart.

An empty Explorer window or a hidden Home view still hosts a view: closing the visible windows is
not the same as clearing the process, and only a restart proves it.

## Things that look like lag and are not

- Defender in `SxS Passive Mode`: that is what it reports when a third-party AV is the registered
  engine. Check `root/SecurityCenter2` `AntiVirusProduct` and list that vendor's processes; a
  network-filtering firewall host in the path adds latency to every connection including model calls.
- A packaged-app launch that never produces a window handle to your `Start-Process` call. It is a
  stub, not a hang.
- `CurrentClockSpeed` equal to `MaxClockSpeed`. Both report base clock; only
  `% Processor Performance` shows whether turbo is engaged.
- A dead network drive that is no longer mapped but still referenced in a shortcut or a recent-items
  list. Enumerate for non-local targets before suspecting the disk; a mapped drive that has gone
  away produces multi-second stalls that look exactly like a failing machine.
