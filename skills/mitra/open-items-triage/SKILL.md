---
name: open-items-triage
description: "Use when asked what is pending, stale or closable."
version: 1.0.0
author: Mitra Hermes
license: MIT
platforms: [windows, macos, linux]
metadata:
  hermes:
    tags: [triage, backlog, pending, estate, audit, hygiene]
    related_skills: [estate-inventory-lookup, weekly-review-planning, evolve-loop, harness-elevation]
---

# Open items triage

## When to Use

- "What is pending / outstanding / still open?"
- "What has been sitting for a month?", "what is stale?", "what can we close?"
- "Which items have to be addressed and which run in the background?"
- After a long build stretch, to find what got left behind.

Use `weekly-review-planning` instead when the backlog is Anirudh's own calendar, promises and project
commitments. This skill is for the backlog of the estate itself: code, jobs, queues, storage. Use
`estate-inventory-lookup` when the question is whether something exists, not whether it is finished.

## The rule that decides the whole answer

A connector is a transport, not a backlog. Calling every MCP server and reporting "no open items" is a
false clean bill: a repo can hold zero issues while the live harness runs a commit that exists on one
disk and nowhere else. Every surface here is a **comparison of two sides** - local vs remote, running
vs scheduled, folder vs its own stated shape, queue vs its dispositions. Reading one side produces
inventory, not backlog. Report which surfaces you compared and which you only reached.

## Procedure

1. **Confirm reachability, cheaply.** One authenticated call per connector (identity, one list) so you
   can state which integrations are live. Then leave them: reachability is not the answer.
2. **Sweep the state surfaces** in `references/estate-state-surfaces.md`. Each entry names the two sides
   to compare and the command that compares them.
3. **Age every item in days from today.** Compute it; never estimate. The first line of the reply carries
   the oldest age and whether anything actually crossed the window asked about. "Nothing is older than N
   days" is a real verdict and often the most useful sentence in the reply.
4. **Bucket each item into exactly one place** (see Output shape) and attach the evidence that puts it
   there: a count, a hash, a date, a path, a field.
5. **Order the buckets by risk, not by age.** A commit that exists on one disk outranks a 20-day-idle
   empty repo, however much older the repo is.
6. **State coverage** - surfaces compared, surfaces skipped, and why. An unqualified "everything open"
   is a claim of exhaustiveness you did not earn.

## Output shape

Use these buckets, in this order, with these words - they are the ones he asks in:

1. **Verdict** - oldest age, whether the window was exceeded, and where the items actually live.
2. **Already closed (verified)** - each with the count or state that proves it is closed.
3. **To close now** - stale, safe, reversible. One line each: what it is, why it is dead, its age.
4. **Must address** - risk-ordered; say what breaks or is being served wrongly if it is left.
5. **Background** - safe to run once he says go; name the effort and what it unblocks.
6. **Needs his word** - batch every yes/no, approval and hour of his time into one numbered list he can
   clear in a single sitting.

A surface inventory works as a table at the top; the buckets stay prose. No bucket without an age or a
count. Verdict before reasoning, reasoning clearly separated (`#user.answerfirst`).

## Pitfalls

- **A green connector with zero items is not a clean bill.** Issue trackers go unused on single-owner
  estates, so zero issues and zero PRs is the normal state, not a healthy one. Say the tracker is empty
  and move to git working state, which is where unbacked work actually shows up.
- **Paused is not done.** A paused job is an open item, and the question is whether to resume or remove
  it: read what the job targets first. A job still pointing at a retired store must be removed, not
  resumed, or it becomes a trap that fires once and corrupts state.
- **A proposal queue is the backlog, and its disposition column is the count.** Unattended processes
  leave work there and only the owner can close it. Read per-row disposition, never assume the file's
  header or a short-looking table means nothing is waiting; an empty queue for a long stretch is itself
  a warning, not a success.
- **Owner-gated work is never "background".** Anything that would create memory, rules, categories or
  change client/person records waits for his approval (`#own.unattended`), even when executing it is five
  minutes of typing. It goes under "needs his word".
- **A folder's README is a contract.** Diff the stated shape against the actual listing: extra entries at
  the root, and claims inside the README that are now false (a junk folder stated to hold hundreds of MB
  and actually empty), are both backlog - and the stale sentence is a separate item from the folder.
- **Distinguish an archive that is dark from one that is deleted.** A store moved or never registered at
  its new root still exists and still matters; verify it in the registry/index before calling recall
  healthy.
- **Validate call arguments before a fan-out.** Pull the schema once with `tool_describe` and use only its
  enum values; a rejected field name or unsupported argument kills that one call inside a batch of ten and
  makes the surface look empty.
- **Never walk a synced tree unbounded.** Bound with `-maxdepth` or target a named root; Dropbox and
  OneDrive placeholder walks blow the foreground time ceiling and return nothing.
