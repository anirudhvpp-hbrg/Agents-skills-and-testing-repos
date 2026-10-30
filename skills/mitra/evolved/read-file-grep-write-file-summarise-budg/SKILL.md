---
name: read-file-grep-write-file-summarise-budg
description: "Use when a read_file, grep, write_file summarise pass must run within a budget (observed procedure)."
version: 1.0.0
author: Mitra Hermes
license: MIT
metadata:
  mitra:
    source: evolution
    kind: evolved
    occurrences: 2
    tools: [read_file, grep, write_file]
---

# read-file-grep-write-file-summarise-budg

This procedure was observed **2 times** and produced a result. It exists because the same shape of work kept recurring.

**Work shapes it served**: summarise-budget-spreadsheet, summarise-these-meeting-notes

## Steps

1. Read the request and name the inputs you were given.
2. Use the tools in the order that worked before: `read_file` → `grep` → `write_file`.
3. Check the result against the request before answering; if a step failed, say which one.
4. Report what changed, what is verified, and what is left.

## When not to use it

- The request is a one-off with a different shape. Adapt, do not force the steps.
- A step needs a tool this install does not have. Say so instead of simulating it.

<!-- evolved by mitra-hermes-symbiote from observed turns -->
