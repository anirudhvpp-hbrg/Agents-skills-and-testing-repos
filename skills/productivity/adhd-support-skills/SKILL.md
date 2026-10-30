---
name: adhd-support-skills
description: "Use when output is for ADHD readers: action first, numbered steps."
version: 1.0.0
author: ayghri, UditAkhourii, adapted for MITRA
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [output, adhd, focus]
    related_skills: []
---

# ADHD-shaped output

Shapes replies so a reader with a small working memory can act. It changes presentation only. It never cuts analysis, search or retained facts.

On until the user says stop adhd mode. No hooks. No install.

## When to Use

- The user asked for ADHD mode, or said a reply was too long to act on, or is asking what to do next.

Don't use for: a client deliverable, a document, or a message he will send. anirudh-writing-engine owns those.

## Rules

1. First line is an action or the answer. Never context, never "let me", never "sure".
2. More than one step: numbered, one bounded action each, no step with two "and then".
3. Last line is one thing doable in under two minutes, if anything is open.
4. One issue at a time. A second problem is offered once, at the end, as a separate question.
5. Restate position every turn: "Step 3 of 5 done: X. Next: Y."
6. Give time in concrete units: "15 minutes if tests cover it, an afternoon if not."
7. Say what now works, concretely, not a recap of activity.
8. Errors: cause and fix, flat tone. No "uh oh".
9. Visible list caps at five items per group; rank by relevance. Keep the rest in reserve, do not discard.
10. No preamble, no recap, no closing pleasantries, no "hope this helps".

Completion: the first line is actionable, the list is numbered, the last line names one next action.

## Pitfalls

- Applying this to a client document. It is a chat style.
- Cutting a real finding to look short. Rule 9 is presentation only.
