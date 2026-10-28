---
name: learning-lab-specification
description: "Use when writing lab config or lab readiness specs."
version: 1.1.0
author: Mitra
license: MIT
metadata:
  hermes:
    tags: [labs, learning-design, vendor, client-response, enterprise-learning]
    related_skills: [anirudh-writing-engine, comms-recipes, meeting-action-items, upgrad-client-html]
---

# Learning lab specification

For any "draft the lab config / lab instructions / lab readiness response" ask on an enterprise learning programme
(upGrad client tracks: labs built by a vendor such as Nuvepro or a cloud-lab provider, checked by the client's technical SPOC).
The deliverable is an instruction document a vendor can build from, with at most one part the client may receive.

## When to Use

- "Draft the lab config / lab instructions" for a track, diagnostic or cohort.
- A consolidated lab-readiness or technical response owed to a client after their lab check failed.
- A vendor-facing provisioning brief (IDs, sizing, software, cloud services, spend, support).

## Procedure

1. **Search memory first** (`memory_search` "<track> lab config"). Earlier sessions often left a context note in
   `Downloads\Mitra Artifacts\Client - <Client>\` (e.g. `<date> - <Track> - <Client> Response Context.md`). Read it before
   searching anything else; a path quoted in memory may have moved into the `Client - <Client>` subfolder, so search the
   folder by filename if the direct read fails.
2. **Pull sources through the Dropbox MCP** (`mcp__dropbox__search` then `get_file_content` by `file_id`). Useful queries:
   "<Track> lab", "<Client> lab configuration", "Lab Provisioning", "Labs Config Tracks". Prefer the
   `0. AP Persistent AI Brain/Meeting Intelligence/normalized/` copy of a transcript; the many `snapshots/` and `MITRA-SAFE-ZONE`
   hits are duplicates. Highest-value sources, in order: the client's acceptance/check result (their red-flag sheet), the call
   where their technical checker explained the failures, upGrad's own sent commitments, the vendor provisioning brief, the
   all-tracks labs configuration sheet (per-stage compute tiers), any earlier scoped-lab playbook.
3. **Build the gate table first.** Every client requirement and condition becomes a row: requirement, what closes it, which part
   of the doc. The rest of the document is the detail behind those rows. If an instruction traces to no row, cut it.
4. **Write the parts** in this order: gate table · scope and sizing (stage, headcount, mix, window, IDs incl. client re-check IDs)
   · each environment (access, machine, OS, software, model access) · starter repo and the scripted-vs-learner boundary ·
   persistence and recover script · spend control · health check · client-facing function text · acceptance test and sequence
   from sign-off · decisions · basis/coverage line. Depth for each part: `references/lab-design-patterns.md`.
5. **Pin versions honestly.** Query PyPI live for current releases
   (`curl -s https://pypi.org/pypi/<pkg>/json` → `info.version`, `info.requires_python`), pick the Python version every
   framework supports (check `requires_python` upper bounds), and label the list "current releases, not yet a validated set":
   the lock file produced on the vendor image after the acceptance test is the pin.
6. **Run the writing engine** (`anirudh-writing-engine`): verdict sentence first, claim headers, no section sign, banned-token
   grep before delivery (invoke through the `terminal` tool on the saved file). Save to
   `Downloads\Mitra Artifacts\Client - <Client>\<ISO date>_<Track>_Lab-Configuration-Instructions.md`.
7. **When asked for the note to the upGrad lab owner (e.g. Arjun) on "what to send the vendor"**, derive it from the spec,
   do not re-research. Shape and wording: `references/vendor-request-note.md`. Save beside the spec as
   `<ISO date>_<Track>_Note-to-<Name>_Vendor-Configuration.md`. Write it simple from the first draft (see Rules).
8. **On "write it simpler"**, save a `_simple` copy beside the original (never overwrite), keep every item, decision and ask,
   and cut only wording: no package versions, no script internals, no tagging mechanics.

The gateway MCPs used: Dropbox (search + get_file_content) for transcripts and earlier specs. Gmail has no connector here;
email facts come from the earlier context note, and the reply must say so.

## Rules

- **Trace to the client's own acceptance test, not a generic best-practice list.** The checker re-runs their sheet; a spec that
  maps line by line to it is closable, one that does not invites another round.
- **Script the conditions for practice; leave the learner the decisions that make an agent work.** Pre-build VMs, runtimes,
  locked envs, keys, endpoints, data, tool stubs, tracing, reset. Never prefill agent prompts, task definitions, graph state or
  routing, crew order — that is what is being assessed, and engineers discount a pre-solved lab.
- **Promise a function description, not a lab walkthrough, before the trainer is named and the programme confirmed** — the
  trainer designs the walkthrough, so committing one early creates a deliverable nobody can own.
- **Never resolve a conflict between earlier commitments in the body.** When upGrad's sent mail says one platform/model/price
  and a later internal call says another, list it as a numbered decision with a recommendation; the reply must state which
  commitment changed.
- **Use only the models the client approved, at the tier they approved** (e.g. a "mini" variant). A spend cap agreed on one
  model does not transfer to a pricier one.
- **Dates run from client sign-off (T + n), never from today.** Only absolute dates already in the record are allowed; the
  client's own re-check turnaround is theirs to state.
- **No credentials in the document**, even when source mails carry plaintext lab logins; flag them for rotation instead.
- **Internal notes to the lab owner default to plain language.** He asked for "a more simpler way" after a 1,600-word
  technical note; the accepted version was ~700 words: problems first in plain words, numbered asks with short bullets,
  no tool or version jargon. The detailed spec carries the technical depth; the note only says what to ask for.
- **Mark every position you took for him** ("my call" in the note, and listed in the chat reply): gateway, model tier,
  image/OS, coding-assistant key, headcount rounding, cohorts left out. Also list commitments the note makes in his name
  (e.g. "I will get the re-check ID count from Saina") so he can strike them before sending.
- **Close with coverage:** which sources were read in full, which were not (always name the client's original check sheet if it
  was not re-read — the vendor close-out needs it), and that transcript speaker attribution may be unresolved.

## References

- `references/lab-design-patterns.md` — persistence options, one-command recover script steps (Azure), three-layer spend
  control, health-check output convention, acceptance-test checklist, starter-repo layout.
- `references/vendor-request-note.md` — the plain-language note to the lab owner on what to ask the vendor for: skeleton,
  the nine asks, what to get back, what not to promise, delivery checks. Load with `skill_view`
  (file_path="references/vendor-request-note.md").
