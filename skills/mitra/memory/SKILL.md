---
name: memory
description: "Use when saving or recalling a memory object."
version: 1.0.0
author: Mitra Hermes
license: MIT
metadata:
  hermes:
    tags: [memory, retain, retrieve]
    related_skills: [mitra-memory-store]
---

# Memory calls

Use this when the job is to save a memory or to recall one. The store itself is `mitra-memory-store`. This card is only the call.

| Job | Capability | Risk |
|---|---|---|
| Persist a memory object | `memory.retain` | R0 |
| Hybrid multi-route retrieval | `memory.retrieve` | R0 |

Call the capability. State the inputs, the risk, and what you expect back. If it is not wired in this install, say so and name what is missing. Do not simulate a result.

Folded 2026-10-28 from `memory-retain` and `memory-retrieve`. Those shells are retired.
