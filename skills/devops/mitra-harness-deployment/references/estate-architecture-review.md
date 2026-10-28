# Estate architecture review: probes and report shape

All probes are read-only. Run independent ones in the same batch. Paths are those of the reference host.

## Probes

| Area | Command | What a defect looks like |
|---|---|---|
| Code | `git -C C:/Users/aniru/Documents/MitraHermes/hermes-fork rev-list --left-right --count origin/main...HEAD`; `git status --porcelain \| wc -l` | second number > 0 means work exists on one machine only |
| Live process | `cat $HERMES_HOME/gateway.pid` (argv, start_time) | argv names a tree other than the repo |
| Shard registry | python: `select * from shards` in `<brain>/index.db` vs `glob('**/*.db')` | a `.db` on disk with no registry row is invisible; a registry with only sessions + memories means corpus and graph are dark |
| Missing shards | `ls <brain>`; `du -sh <dropbox store>/_archive/*/*` | chunks/graph/enterprise exist only in `_archive` |
| Memory composition | `select memory_class,count(*)`, `select source_tier,count(*)`, `select substr(ref,1,40),count(*) ... group by 1 order by 2 desc` on `core/memories.db` | most rows `atomic`/`e4` with refs under bulk-ingest folders means library rows are posing as memories |
| Devices in store | `select device,count(*) from memories` | one device value means no multi-device writes exist yet |
| Mirror | `tail C:/MITRA/tools/mirror.log`; head of `<brain>/sessions/md/MANIFEST.md` | `total entries mirrored: 0` means the task runs without `MITRA_BRAIN_ROOT` |
| Cron and tasks | `$HERMES_HOME/cron/jobs.json` (id, name, enabled, schedule); `schtasks /query /fo csv` | jobs that point at retired roots |
| Error noise | `grep -iE 'error\|exception' errors.log \| cut -c1-200 \| sort \| uniq -c \| sort -rn \| head` | one repeating error in the thousands buries the real ones |
| Network | `"C:/Program Files/Tailscale/tailscale.exe" status` | `NoState` or not logged in means no client can reach the hub |
| Update loop | `find ~/Dropbox -maxdepth 4 -name updates.json` | absent means fleet updates are manual |
| Restarts | tail of `logs/gateway-exit-diag.log` (`previous_unclean_exit`) | repeated unclean exits within minutes |

Also read the recalled-memory block attached to the current user turn. Its noise ratio is a direct, free probe of recall quality.

## Report file

Save to `Dropbox\1. All Important Docs\2. Notes and Knowledge\Infrastructure Diagnostics\MITRA-Architecture-Review-<date>.md`. Sections, in this order:

0. Verdict (3-4 lines; name the weakest part even when it is not the one the user asked about)
1. What exists, measured (table: layer, state, evidence)
2. Findings ranked by multi-device impact (number, mechanism, fix)
3. Target architecture (Body / Mind / Device State; one-writer hub, client outbox; rules that make it not fail)
4. Options table (cost, AI connectivity, Win/Mac/Android, data locality, failure mode) plus a one-line trade-off
5. Plan, with a gate per step; mark which steps need no decision
6. Not checked

After writing, add one memory fact: the headline defects and the report path.
