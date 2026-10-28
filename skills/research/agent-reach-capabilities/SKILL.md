---
name: agent-reach-capabilities
description: Use when a task needs a method from the reviewed repos.
version: 2.0.0
author: MITRA
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [references, methods]
    related_skills: []
---

The reviewed repos were read for methods, not installed as runtimes. Nothing here is callable. Each line names the method, the skill that now carries it, and what was refused.

## When to Use

- A task needs one of these methods and you need to know where it actually lives now.

## Methods and their homes

- Persistent planning on disk -> skill planning-with-files. Hooks from that repo refused.
- Page taste and anti-slop rules -> skill taste-skill. Node gallery dealer refused.
- Figure grammar -> skill diagram-design. 45 types and 6 scripts carried over.
- ADHD output shaping -> skill adhd-support-skills.
- Safe folder sorting -> skill tidybot, which delegates to file-organize.
- Prompt-design fragments (system_prompts_leaks): reference only, at .batch7-review. Do not install 232 skills.
- Academic research skill set (Imbad0202): reference only, .batch7-review.
- Prompt optimiser (linshenkx): reference only, .batch7-review.
- langfuse: observability semantics only. The Postgres/Redis/ClickHouse stack is refused.

- Agentic search / AI answer engines / GEO (33 repos: MindSearch, Vane, scira, PageIndex, GraTAG, memfree, open-geo, …) -> settled note Downloads\Mitra Artifacts\2026-10-26-Autonomous-Search-and-Agentic-Retrieval-Settled-Architectures.md; per-repo pointer SKILL.md drafts in Mitra Artifacts\repo-skill-mds\skills\ (not installed).

## Turning a repo batch into skill docs

1. Resuming a restored session: list Downloads\Mitra Artifacts by mtime and open the newest batch folder before asking; the dumps and any settled note show where the work stopped.
2. Generate pointer SKILL.md drafts by script from the dumps (frontmatter name/description, When to use, source facts, link to the dump), into an artifacts folder, never into the live Skills tree.
3. Check every description by eye. A README's first prose line is often an install command (`git clone …`), a language-switch link, an image path or the file's own meta note; rewrite those by hand and tell the user which ones came from your own knowledge rather than the dump. Flag descriptions left in a non-English language.
4. Before installing, recommend one consolidated class skill over N near-identical pointer skills, because N pointers that all match the same request crowd skill routing. Install only on his choice.

## Refused

LangGraph runtime, Leantime, hyperframes rendering, system-design-simulator, sequential-thinking and Context7 MCPs, and every attack toolkit named in security-magic-words. Do not install them to satisfy a request in this skill.

Completion: the answer points at a skill that runs, never at a repo to clone.
