---
name: planning-with-files
description: Use when a task needs a plan file on disk.
version: 1.0.0
author: Othman Adi, adapted for MITRA
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [planning, files, tasks]
    related_skills: [diagram-design]
---

# Planning with files

Disk is the working memory. The chat is not. Claude hooks from the upstream repo do not run here. Do not call them.

## When to Use

- A task that will take 5 or more tool calls, or must survive this turn.
- Resuming work that already has a task_plan.md.

Don't use for a one-step answer, a status ping, or a single file edit.

## Procedure

1. Look in the work directory for task_plan.md, findings.md, and progress.md. If they exist, read task_plan.md before the next decision. Do not overwrite them.
2. If they do not exist, write all three with write_file before implementation. Put them in the work directory. If there is no project directory, use the scratch directory and say so.
3. task_plan.md phases are `### Phase N: Name`, each with exactly one line: `**Status:** pending`, `**Status:** in_progress`, or `**Status:** complete`. A checklist without those lines is not a plan.
4. After every two reads or searches, append what was learned to findings.md. A finding not written down is lost.
5. After a phase changes, set its Status, name one next action under `## Next Step`, and append the files touched to progress.md. Log every error in the plan as Error, Attempt, Resolution.
6. todo_list may mirror the phases for this session. It does not replace the files.

Completion: the three files exist, the active phase status matches the work just done, and the next action is one line.

## Skeleton

Write this shape, then fill it. Do not replace the status lines with a compact custom format.

    # Task
    ## Next Step
    one action
    ## Phases
    ### Phase 1: Name
    **Status:** in_progress
    ### Phase 2: Name
    **Status:** pending
    ## Errors Encountered
    | Error | Attempt | Resolution |
    |---|---|---|

findings.md starts with `# Findings`. progress.md starts with `# Progress` and a dated line per phase.

## Pitfalls

- Two plans for one task. One owner. A worker does not rewrite the shared plan.
- Starting implementation before the files exist.
- Treating a chat summary as the plan.
