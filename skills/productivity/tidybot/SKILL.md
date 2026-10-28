---
name: tidybot
description: Use when sorting and renaming a messy folder safely.
version: 2.0.0
author: mondaychen (upstream), adapted for MITRA
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [files, sorting, safety]
    related_skills: [file-organize, file-highway]
---

# Sorting a folder safely

The upstream tidybot CLI is a Node app and is not installed. Do not install it. The safe behaviour it exists for is already in this estate, and that is what runs.

## When to Use

- A messy folder must be sorted, categorised or renamed.
- The user names tidybot.

Don't use for a single file, or for deleting anything.

## Procedure

1. Use skill file-organize to scan the named folder and build the plan. That skill already owns the split rule, the ledger and the no-delete rule.
2. Build the plan as data first: one row per file with source, destination, new name (only if the current name is unhelpful: UUID, scan0001, download (3), IMG_1234) and a reason under 15 words.
3. Show the plan with counts before touching disk: a per-destination histogram plus the total, not the total alone. The histogram is what exposes a routing rule that matched nothing. Nothing moves on this step.
4. After the user approves that exact plan, move it. For a handful of paths or a whole tree, `highway` / `highway --move` (it verifies and journals, and `--undo <job>` reverses). For thousands of individual file→file renames inside one volume, one script that walks the approved plan rows and calls `os.replace` — a 3,000-item `--pairs` command line does not fit an argument list, and same-volume rename copies no bytes anyway. Write the journal and a `reset.py` beside it BEFORE the first move, so the undo exists even if the run is interrupted.
5. Write the journal and report planned, done, failed, skipped with totals reconciled.

Completion: every file in the scan has one row, the journal exists, totals match, and no file was deleted.

## Rules

- Ambiguous file: leave it in place with a reason. Never guess a destination.
- Name collisions: suffix with the date, never overwrite.
- Duplicates: report them; deleting needs approval per owner bulk rule.
- Renaming: keep the extension; lowercase it only if asked; no special characters.

## Pitfalls

- Using the upstream CLI. Not installed, not needed.
- Moving before approval. Owner rule requires the itemised plan first — counts alone are not the plan.
- Trusting "every file assigned" as proof the routing works. Read the destination histogram: a map keyed on one separator (`a/b`) and a walker emitting the other (`a\b`) strands every file in the review sink with a green total.
- Writing the plan and the journal in the same script run without a dry pass. Build the plan, print it, get the yes, then apply the same JSON — never re-classify at apply time, or the approved plan and the executed plan differ.
- For Notion or workspace exports, read the notion-export-sorting reference inside the file-organize skill: it carries the anatomy, routing table and date rules. Windows MAX_PATH breaks a naive extract of those trees, so use the `\\?\` prefix.
