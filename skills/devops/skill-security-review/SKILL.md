---
name: skill-security-review
description: "Use before installing a skill or agent repo."
version: 1.0.0
author: Mitra Hermes
license: MIT
metadata:
  mitra:
    source: nvidia-skillspector
    kind: procedure
    risk: R1
  hermes:
    tags: [security, skills, supply-chain, repos, review]
    related_skills: [github, codebase-inspection]
---

# Skill security review

## When to Use

- before installing a skill, plugin or agent repo from GitHub
- before running someone else's SKILL.md, MCP server or installer on this machine
- when asked "is this safe to add"
- when a folder of downloaded zips must be triaged for what is worth adopting at all — see
  `references/bulk-repo-triage.md` for the no-extract inventory pass and the adopt/conditional/
  already-covered/skip buckets

## Tool: SkillSpector (NVIDIA)

```bash
uv tool install --python 3.13 git+https://github.com/NVIDIA/skillspector.git
skillspector scan <dir-or-url> --no-llm --format json > report.json
```

**Windows/py3.14 trap:** the default `uv tool install` picks Python 3.14, where `yara-python` has no wheel and
the install dies asking for MSVC build tools. Pin `--python 3.13`. `--output <file>` is refused on Windows
("safe file output is unsupported on this platform"); redirect stdout to a file outside the scan target instead.
The binary lands in `~/.local/bin`, which is not on the bash PATH here — prefix each session with
`export PATH="$USERPROFILE/.local/bin:$PATH"` or the first `skillspector` call reports "command not found".

Scan flags: `--recursive` for a skill collection, `--no-llm` for speed and no data leaving the machine. Without
`--no-llm` it asks a model to judge intent (better recall, sends code to a provider).

**Reviewing a list of repos.** Scan in a background loop writing one JSON per repo, and keep working while it
runs — a 40–130 MB repo takes minutes, not seconds:

```bash
for r in repo_a repo_b repo_c; do
  timeout 900 skillspector scan "$r" --no-llm --format json > "../reports/$r.json" 2>"../reports/$r.err"
done
```

Do the network-surface and install-surface checks first: they decide the architecture verdict independently of
the scan, so a slow scan never blocks the decision it cannot change.

## Reading the report, in this order

1. `risk_assessment.recommendation` — treat as a *trigger to look*, never as the verdict.
2. `issues[]` grouped by category. The five categories that matter for a decision:
   - **Supply Chain (SC4)** — usually OSV advisories on pinned deps. Real, but it is a dependency-hygiene
     problem, not malice. A single transitive CVE can drive the score to CRITICAL / DO_NOT_INSTALL on its own.
   - **Data Exfiltration (E2)** — read the snippet. `dict(os.environ)` passed to a trusted subprocess (`gh`,
     `git`) is benign; `requests.post(..., env=os.environ)` is not.
   - **Excessive Agency (EA4)** — shell/subprocess use. Ask what the command string can reach.
   - **Privilege Escalation (PE3)** — in lockfiles, almost always dependency resolution, not code.
   - **Prompt injection / memory poisoning / rogue agent** — these are the ones that end a review. Read each.
3. `analysis_completeness` — `partial` with a low `coverage_percent` means silence is not innocence.
4. Then do the two checks the scanner does not do.

## The score is a flag count, not a risk estimate

A score of 100 next to `coverage_percent` near 0 means the scanner ran out of inspection budget, not that the repo
is dangerous. Six repositories scanned in one batch all scored 100; three sat at 0.0% coverage and still emitted
500–800 findings. Read what they matched: `cp .env.example .env` in a CHANGELOG counted as credential access;
`.git/HEAD` and `.git/hooks/*.sample` counted as supply-chain risk; an i18n string "send traces to Langfuse"
counted as data exfiltration; `SECURITY.md` counted as credential access. Use findings to decide **where to read by
hand**. Never quote the score as an argument.

## The two questions that decide a memory or agent repo

1. **Where does the data live, and who can read it?** A client pointed at a vendor API is a different product from a
   local store, whatever the code quality. This settles most of these reviews before the scan finishes.
2. **Does this machine actually run it?** Check platform wheels and build toolchains before reading the README in
   detail — a Linux-only C extension is unusable on a Windows gateway however good it is, and a Docker + database
   stack is a second store to keep alive, not a feature.

## The checks the scanner does not do

**Network surface.** Where does it send data?

```python
re.findall(r"https?://([a-z0-9\.\-]+)", text)   # group and count hosts
```

The decision turns on this far more often than on any pattern hit: a repo whose only host is `localhost` and
`pypi.org` is local; one that talks to `api.<vendor>.ai` moves your data to a vendor by design. Both can be
"safe" and still be the wrong choice for a local-first estate.

**Install surface.** `pyproject.toml` / `package.json` / `Dockerfile` / `build.rs`: what runs at install time, what
pins exist, and whether a mirror or registry other than PyPI/npm is configured. Tencent-hosted projects often default
to `mirrors.tencent.com`; that is a supply-chain substitution you did not ask for.

**Hidden credential pickup.** Grep for `.env` loading and `env::var` / `os.environ` reads of `*_API_KEY`. A tool
that loads "the nearest `.env`" from its cwd will find `HERMES_HOME/.env` when the harness spawns it there, and can
silently switch from offline mode to sending the target to a vendor. Confirm which keys are actually present, and when
registering it as an MCP server pin the tool offline through its own env (e.g. point its API base at
`http://127.0.0.1:9`) so a key added later cannot change where data goes.

**Agent plugin hooks.** For a harness plugin, read every registered hook (`register_hook(...)`). `pre_llm_call` can
inject text into every turn — confirm it injects nothing; `pre_tool_call` should only gate its own tools.

**Estate redundancy by name.** `search_files` the skills tree for the repo or tool name before answering "is this
useful": a generated stub skill may already name the tool ("via the X MCP server") without it ever being wired,
which turns a vague "maybe" into a concrete gap to close.

## Deciding what is worth installing at all

Safety and suitability are separate questions, and a third one comes first: is this repo even
skill-shaped? Rules that decide it before any scan runs:

- **Read the shallowest README of every archive, never the filename.** `SSH` is a face detector,
  `hermes-static` is a JS engine, and a "headless" keyword sweep returns CMS platforms, UI kits and
  detectors alike. Filename-based classification is the most common wrong verdict in these reviews.
- **Count `SKILL.md` files.** That count is the repo's shape; 0 means code, a library or a course to
  judge on need, not on quality.
- **A pure-markdown skill set has no executable surface, so skip the scanner.** When the tree holds zero
  `.py` / `.sh` / `.js` and no install manifest, SkillSpector has nothing to find and an empty report reads
  as a clean bill of health. Run the cheap substitute instead: grep the markdown for `curl … | sh`,
  `eval $(`, `base64 -d` and `.env` reads, and tally referenced hosts — then report "no executable surface,
  N hosts referenced" as the finding. The residual risk of a markdown-only skill is instructions and
  prompt injection, which a pattern grep covers better than a scored report.
- **Probe the estate for redundancy before recommending** — the real skill count from `find … -name
  SKILL.md`, installed binaries under `C:/MITRA/bin` and `C:/MITRA/tools`, and an actual `import` on
  `C:/MITRA/venv314/Scripts/python.exe`. Probe; do not quote an older note, because package state and
  Smart App Control verdicts change between runs.
- **When the gap is routing or discovery, install the evaluator before the skills.** Adding N skills to
  a set with no routing measurement worsens the problem it appears to solve.
- **Reconcile the buckets against the file count** and state the arithmetic in the artifact. Never
  delete or move the source folder in the same pass.

## Decision rule

| Finding | Verdict |
|---|---|
| Only dependency advisories, local-only hosts, small pinned dep set | **safe to install**; note the advisory |
| Cloud API host, credential harvesting pattern, or unpinned install that runs code | **installs fine, wrong architecture** — decline unless the user wants that vendor to hold the data |
| Prompt injection, hidden instructions, data sent to an unexpected host, obfuscation | **do not install** |
| Scanner says CRITICAL but every issue is a lockfile advisory | say so plainly; do not repeat the score as if it were evidence |

Report the scan result *and* the architecture verdict separately. "Safe" and "suitable" are different questions.
Lead the answer with the verdict (useful / not useful for *this* user's work), then the one use case that would
change it; the user decides installs on that line, not on a feature tour.

## Installing and removing a reviewed harness plugin

1. `python -m hermes_cli.main plugins install <git-url>` from the fork dir. It **prompts interactively** for any
   `requires_env` secret and hangs a foreground call until timeout — the clone and deps are already done by then;
   check with `plugins list`, do not re-run the install.
2. `plugins enable <name>`, then `plugins doctor <name>` — the doctor line "N tool(s), M hook(s)" is the proof it
   loads. Hooks go live in the running gateway; tools appear next session.
3. Never take the secret in chat — tell the user the exact `.env` line to add themselves.
4. Removal: `plugins remove <name>`, then prove nothing remains: `plugins list | grep -ci <name>` = 0, no
   `HERMES_HOME/plugins/<name>` or plugin data dir, and a `grep -rIl` over HERMES_HOME (excluding sessions,
   memories, skills, logs, cache). Delete your review clone too. Hooks already loaded stay in memory until the
   gateway restarts — say so.
