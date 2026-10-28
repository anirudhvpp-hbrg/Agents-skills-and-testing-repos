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
3. Show the plan with counts before touching disk. Nothing moves on this step.
4. After the user approves that exact plan, move with highway, not robocopy or a Python loop.
5. Write the journal and report planned, done, failed, skipped with totals reconciled.

Completion: every file in the scan has one row, the journal exists, totals match, and no file was deleted.

## Rules

- Ambiguous file: leave it in place with a reason. Never guess a destination.
- Name collisions: suffix with the date, never overwrite.
- Duplicates: report them; deleting needs approval per owner bulk rule.
- Renaming: keep the extension; lowercase it only if asked; no special characters.

## Pitfalls

- Using the upstream CLI. Not installed, not needed.
- Moving before approval. Owner rule requires the itemised plan first.
