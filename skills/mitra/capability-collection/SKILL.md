---
name: capability-collection
description: "Use when updating the capability collection repo."
version: 1.0.0
author: Mitra Hermes
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [estate, agents, skills, plugins, guardrails, github]
    category: mitra
    related_skills: [github, estate-inventory-lookup]
---

# Capability collection

## When to Use

Load this when the user asks to update, publish, or refresh the unified capability collection: agents, skills, estate plugins, and guardrails in `Agents-skills-and-testing-repos`. Do not load it to look up whether a skill exists.

Publish a snapshot of the estate's agents, skills, estate plugins, and identity rules into the private collection repo. Finding whether a capability exists is `estate-inventory-lookup`, not this skill. Push proof is the blob check in the `github` skill, not a working-tree hash.

## Shelf

- Remote: `https://github.com/anirudhvpp-hbrg/Agents-skills-and-testing-repos` (private). Confirm `private` via the API before pushing identity rules. A public repo is a stop, not a push.
- Clone: `C:\Users\aniru\Documents\MitraHermes\Agents-skills-and-testing-repos`. Never put the clone in Dropbox.
- This repo is a snapshot. Live sources stay where they are until the user says the repo is the source of truth. Do not retarget junctions or move the live trees.

## What to copy

| Dest | Source | Include |
|---|---|---|
| `agents/` | `Dropbox\MITRA\40 MITRA\40 Agents` | the tree |
| `skills/` | `Dropbox\0. AP Persistent AI Brain\Skills` | the tree |
| `plugins/mitra` | `hermes-fork\plugins\mitra` | estate plugin |
| `plugins/mitrasql` | `hermes-fork\plugins\memory\mitrasql` | estate plugin |
| `plugins/antigravity` | `hermes-fork\plugins\model-providers\antigravity` | estate provider |
| `plugins/antigravity-google` | agent-home `plugins\model-providers\antigravity-google` | live provider |
| `plugins/ponytail` | agent-home `plugins\ponytail` | installed plugin |
| `plugins/session-export` | agent-home `plugins\session-export` | estate plugin |
| `guardrails/` | `Dropbox\MITRA\40 MITRA\00 Identity` | markdown and `schema/` only |

Upstream Nous plugins stay in `mitra-hermes-agent`. Do not copy `hermes-fork/plugins` wholesale. Product test trees are not this shelf.

## Exclude before commit

Skip `__pycache__`, `.git`, `node_modules`, `.venv`, `devices/`, `LOCAL-STATE*`, directory names containing `stale` (for example `_antigravity-stale-*`), and any `.env`, `auth.json`, `credentials.json`, `*.key.json`, `*.pem`, `*.key`. Do not skip `__init__.py` or other files whose name merely starts with `_`.

Scan the destination for real token shapes (`ghp_`, `github_pat_`, `sk-` longer than a placeholder, `AKIA`, private-key blocks). `sk-xxxx` and `${API_KEY}` in docs are placeholders, not secrets. A hit that is not a placeholder blocks the push.

## README

The repo README is a catalog, not a one-screen summary. Keep it: what the shelf is and is not (snapshot, not the live source; not the product repo), each agent card with its job, each plugin with author and job, each guardrail file, every skill listed by category, what was left out and why, and how a push is proved.

A README-only ask does not recopy the trees. On a refresh, rebuild the category table from the tree. Patching the count and leaving the old names lists cards that were retired. Do not replace the catalog with a short template. Before commit, the category counts must sum to the `SKILL.md` count, and each row's names must be unique and the same length as its count.

A skills copy also picks up live edits that are not the change you just made. Commit them. Say they are snapshot drift, in a separate clause from the merge. Do not reset them to make the diff pure.

## Steps

1. `git fetch` the clone. If it is missing, `git clone` into the path above. No `gh` on this host: `GIT_TERMINAL_PROMPT=0` and Git Credential Manager.
2. Copy the four collections with the excludes. If a retire just ran on the live skills root, re-list those directory names first. A verified zip does not mean they stayed gone. Do not copy restored shells into the snapshot. Count `AGENT.md` and `SKILL.md` in source and dest. They must match, and both must be greater than zero, before commit. Say which tree the count belongs to. After the copy, each plugin dest must still contain its `__init__.py`. An ignore that skips every name starting with `_` deletes those files and other real helpers (`_raster.py`, `_hermes_home.py`). If the staged diff deletes them, `git reset --hard HEAD` and recopy. Do not commit that diff.
3. Commit with the author already on the repo (`git log -1 --format='%an <%ae>'`), not a new identity.
4. `GIT_TERMINAL_PROMPT=0 git push`. Prove it with the blob check in the `github` skill.
