---
name: github
description: "Use when working with GitHub via the gh CLI: PRs, issues, reviews, repos, auth."
version: 2.0.0
author: Ben Barclay (benbarclay), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [github, gh, git, pull-requests, issues, code-review, repos, auth, ci]
    category: software-development
    related_skills: [codebase-inspection, requesting-code-review]
---

# GitHub

Work GitHub end to end with the `gh` CLI (REST fallback where noted): auth,
issues, the PR lifecycle, issue-to-PR delivery, code review, and repo
management. This skill consolidates six former skills; each workflow lives
complete in its reference file — ALWAYS read the matching reference before
starting that workflow, the body below only routes.

## Routing

| Task | Read first |
|---|---|
| Auth broken / new machine / token or SSH setup / gh login | `references/auth.md` |
| Create, triage, label, assign, close issues | `references/issues.md` |
| Branch, commit, open PR, watch CI, merge | `references/pr-workflow.md` |
| Carry an ISSUE to a verified PR (full delivery loop) | `references/issue-to-pr.md` |
| Review someone's PR: diffs, inline comments, verdict | `references/code-review.md` |
| Clone/create/fork/archive/delete repos, remotes, releases, "list all my repos" inventory, 403 on a repo-admin call | `references/repo-management.md` |

Supporting assets: `scripts/gh-env.sh` + `scripts/git-credential-token.py`
(auth helpers), `templates/` (PR bodies, bug report, feature request),
`references/ci-troubleshooting.md`, `references/conventional-commits.md`,
`references/github-api-cheatsheet.md`, `references/review-output-template.md`.

## Core discipline (applies to every workflow)

- Preflight once per session, cheapest first: is a GitHub tool already in this session
  (`mcp__github__*` from a configured GitHub MCP server)? Then `gh auth status`. Only when
  neither exists do you fall back to `references/auth.md` and `git`-only mode.
- Prefer `gh` over raw REST; drop to `gh api` only for endpoints the
  porcelain lacks (the cheatsheet lists them).
- Never report CI green without checking `gh pr checks` yourself; never
  claim merged without verifying `state,mergedAt`.
- Read full context before writing: `gh issue view --comments` /
  `gh pr view --comments` — decisions live in threads, not titles.
- Sweep for duplicates before creating anything:
  `gh pr list --search` / `gh issue list --search`.

### Without `gh` on the host

`gh` is a convenience, not a prerequisite — every repo workflow above still runs on
plain `git` when the CLI is absent or refuses:

- Auth test before a push, no interactive prompt:
  `GIT_TERMINAL_PROMPT=0 git ls-remote origin -h refs/heads/main` — a hash back means
  HTTPS credentials are wired (Git Credential Manager on Windows); a prompt or 401 means
  go to `references/auth.md` instead of retrying blind.
- No global git identity: commit with per-invocation identity taken from the repo's own
  history — `git log -1 --format='%an <%ae>'` then
  `git -c user.name="…" -c user.email="…" commit ...`. Keeps authorship uniform without
  mutating global config.
- A private repo returns 404 to a browser session that is not signed in. That 404 says
  nothing about the repo, your credentials or the push — do not use page rendering as
  evidence either way.
- **A configured GitHub MCP server covers the API-shaped work `gh` would do.** When
  `mcp__github__*` tools exist (`get_me`, `list_issues`, `list_pull_requests`,
  `pull_request_read`, `create_or_update_file`, `search_code`), use them for reads and
  writes that need the GitHub API, and keep plain `git` for push/fetch and byte-level
  verification. Check before concluding something is impossible without `gh`. Tools
  register at agent startup, so a server added mid-session only appears in the next one
  (`/reload-mcp` in an open session).
- Setting up that server, or diagnosing one that will not appear, lives in the
  `hermes-agent` skill under its native-MCP reference.

## Verification

- The workflow's own reference file defines done for that task.
- Cross-cutting: every claim about remote state (CI, merge, release,
  issue state) is backed by a fresh `gh` read, never memory.
- Prove a push by the committed blob, not the push banner and not the working-tree file. After `git fetch origin`, `git rev-parse HEAD` must equal `git rev-parse origin/<branch>`, and `git rev-parse HEAD:<path>` must equal `git rev-parse origin/<branch>:<path>`. Do not hash the checkout against `git cat-file -p` when `core.autocrlf` is on: checkout rewrites LF to CRLF, so those hashes differ even when the remote blob is exact.


Estate notes relocated from MEMORY.md on 2026-10-21 (verbatim, may be stale): references/estate-notes.md
