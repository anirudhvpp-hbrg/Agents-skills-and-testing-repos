# Turn latency forensics (MITRA harness)

Where the seconds go when a turn takes minutes. Everything here is read-only and comes from the harness's own logs
and `state.db`; the host is measured once, only to exclude it.

The two terms:

```
turn_seconds ~= api_calls_per_turn x seconds_per_call
seconds_per_call grows with tokens carried, which is (input_tokens + cache_read_tokens)
```

Report the product too, not just the parts: three turns in a row that grew 2x in round-trips and 1.5x per call is a
3.6x regression, and that sentence is the answer he wants first.

## Trend per day, from the gateway log

```bash
H="$HERMES_HOME"; cd "$H/logs"
grep -h "response ready" gateway.log* 2>/dev/null \
  | sed -E 's/^([0-9-]{10}).*time=([0-9.]+)s api_calls=([0-9]+).*/\1 \2 \3/' \
  | awk 'NF==3{d=$1;n[d]++;s[d]+=$2;a[d]+=$3; if($2>m[d])m[d]=$2}
         END{printf "%-12s %6s %10s %10s %8s\n","day","turns","avg_s","avg_calls","max_s";
             for(x in n) printf "%-12s %6d %10.1f %10.1f %8.0f\n",x,n[x],s[x]/n[x],a[x]/n[x],m[x]}' | sort
```

Divide `avg_s` by `avg_calls` yourself; that ratio is "seconds per model call" and is the half that is *not* about
round-trips. Include `max_s`: one turn with few calls and a huge time is a stalled call, a different fault from a
long chain.

## Context per call, from the session ledger

`started_at` is a float epoch. `sessions.api_call_count`, `input_tokens`, `cache_read_tokens` are cumulative per
session, so the ratio is the per-call average.

```bash
python - <<'PY'
import sqlite3, datetime as dt, collections, os
c = sqlite3.connect(os.path.expandvars(r"$HERMES_HOME/state.db"))
rows = c.execute('select started_at,api_call_count,input_tokens,cache_read_tokens,coalesce(title,id) '
                 'from sessions where api_call_count>0').fetchall()
by = collections.defaultdict(lambda: [0, 0, 0])
for st, ac, it, cr, t in rows:
    d = dt.datetime.fromtimestamp(st).strftime('%Y-%m-%d')
    by[d][0] += 1; by[d][1] += ac; by[d][2] += (it or 0) + (cr or 0)
for d in sorted(by):
    n, ac, ctx = by[d]
    print(f'{d}  sessions={n:3}  calls={ac:5}  ctx_tok_per_call={ctx/ac:9,.0f}')
print('--- worst sessions ---')
for st, ac, it, cr, t in sorted(rows, key=lambda r: -((r[2] or 0) + (r[3] or 0)) / r[1])[:8]:
    print(f'{((it or 0)+(cr or 0))/ac:9,.0f} tok/call  calls={ac:4}  {str(t)[:44]}')
PY
```

Prompt weight per distinct system prompt:

```bash
python -c "import sqlite3,os;c=sqlite3.connect(os.path.expandvars(r'$HERMES_HOME/state.db'));\
print(sorted(len(p) for (p,) in c.execute('select prompt from system_prompts'))[-6:])"
```

A spread of 17k to 63k characters across one `state.db` is ~12k tokens of instruction added to every call.

## Reading the result

| Shape | Cause | Next probe |
|---|---|---|
| `api_calls` up, `s/call` flat | more round-trips | count tool errors per day in `agent.log*`; look for retry loops and multi-step work |
| `s/call` up, `api_calls` flat | heavier prompt or slower provider | tokens per call above; provider error count per day |
| both up | compound | report the product; the fix is usually context, because it shrinks every call |
| few calls, huge `max_s` | a stalled call | that session's tokens per call; provider status at that minute |
| turns fine, machine sluggish | host, not harness | queue length, disk time, free memory, Defender |

## Wrong turns that look right

- **Blaming the provider from recent noise.** Provider 5xx/timeouts in `errors.log*` can *fall* by 4x while turns get
  slower. Count per day before writing the sentence; a falling count refutes the hypothesis and belongs in the report
  as such.
- **Reading `input_tokens` only.** `cache_read_tokens` is commonly 20-30x larger; 60k vs 128k tokens per call is the
  difference between "normal" and "this is why".
- **Assuming compaction already fixed it.** `messages.compacted = 1` can cover most rows of a session and the session
  still carries 127k tokens per call. Compaction bounds message count, not token cost - read the token ratio.
- **Blaming Dropbox for skill load.** The skills root is a symlink into the synced folder, but walking 157 `SKILL.md`
  files took 0.11 s. Time a walk before attributing latency to the sync client.
- **Counting `python.exe` by name.** Each session is a small parent plus a 150-250 MB child; `Get-Process python`
  reports twice the session count. Group by distinct `CommandLine` instead.
- **Using `state.db` file size as the metric.** A 477 MB database with an 18 MB WAL is not the problem; tokens per call
  is. Size only matters when a single query scans it.
- **Treating idle sessions as harmless.** Sessions opened hours apart each keep their own history warm and their own
  model connection; six of them on a 16 GB box is a real, measurable cost with no work being done.

## Host batch, to exclude it in one call

```bash
powershell -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem) | Select-Object LastBootUpTime,TotalVisibleMemorySize,FreePhysicalMemory | Format-List"
powershell -NoProfile -Command "Get-Counter '\System\Processor Queue Length','\PhysicalDisk(_Total)\% Disk Time' | Select-Object -ExpandProperty CounterSamples | Select-Object Path,CookedValue | Format-Table -AutoSize"
powershell -NoProfile -Command "Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 12 Name,Id,@{n='MemMB';e={[int]($_.WorkingSet/1MB)}} | Format-Table -AutoSize"
powershell -NoProfile -Command "powercfg /getactivescheme"
```

Queue length 0, disk under a few percent and several GB free means the box is not the bottleneck; write those values
into the "checked, not the cause" block rather than leaving the reader to wonder.

## Coverage line

State what you did not measure. Provider-side queueing versus prompt-processing time cannot be split from these
logs alone, and per-call tool time is bundled into the turn figure; say that instead of implying the split is known.
