---
name: harness-elevation
description: "Use when elevating harness, checking bloat, or verifying."
version: 1.0.0
author: Mitra Hermes
license: MIT
platforms: [windows, macos, linux]
metadata:
  hermes:
    tags: [harness, elevation, governance, verification, anti-bloat]
    related_skills: [evolve-loop, prove-gate-first, hermes-agent]
---

## When to Use

Use when verifying deliverables, auditing memory bloat, checking harness edits, or sanitizing external data.
Triggers: "elevate the harness", "check bloat", "verify deliverable", "is every aspect synchronized", "sanitize input".

Not for: low-level gateway/venv repairs (use `mitra-harness-deployment`), or agent coding loops (use `hermes-agent`).

# Harness Elevation Skill

Governs the six foundational capabilities from DeepInfer and Harness² via the `elevation` CLI.

## CLI Usage

The `elevation` tool is on PATH (via `~/bin/elevation`).

```bash
# 1. Audit memory usage & procedural bloat (CAP-02)
elevation governor

# 2. Verify a deliverable before concluding turn (CAP-03)
elevation verify <path_to_file> [source_brief_path]

# 3. Sanitize untrusted web extract or external document (CAP-04)
elevation shield <path_to_file>

# 4. Compress long conversation trajectory using SWA replay (CAP-05)
elevation replay <turns_json_file>

# 5. Contrast two harness runs before promoting an edit (CAP-01)
elevation bcp <ref_trace.json> <cand_trace.json>

# 6. Generate speculative drafting & apex verification contract (CAP-06)
elevation speculative <task_id> <prompt_text>

# Run comprehensive regression gate
elevation selftest
```

## Anti-Bloat Rules (Appendix H)

1. **Always-On Prose is Expensive:** Never add procedural instructions (commands, setup steps, multi-step workflows) to `MEMORY.md`. Put them in a triggered Skill or a Script.
2. **Trigger Lines are Mandatory:** Every skill's description must begin with `Use when <trigger>.` within the first 57 characters.
3. **Verify Before Declaring Done:** Never end a deliverable turn without running `elevation verify <file>`.
4. **Behavioral Contrast First:** Never promote a rule or prompt edit without testing on a reference task.

## References

- `references/elevation-governance-protocol.md`: The 6-point estate synchronization checklist and memory bloat remediation protocol.
