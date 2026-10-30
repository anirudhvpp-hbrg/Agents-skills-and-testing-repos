# Mitrapedia subject authoring brief (give to each delegated author; fill the bracketed items)

You write ONE Mitrapedia article about [SUBJECT], one of several subjects of [PROGRAM]. Output is `article.json`; the builder makes both editions. Work autonomously; never fabricate; if evidence does not say it, the article does not.

## Read first
Skill folder `.../mitrapedia-skill/` (or the installed skill): SKILL.md, references/data-schema.md, references/writing-doctrine.md (section 24 matters most), references/structure-by-context.md, references/visualization-notes.md, data/pwc-ibt-decarbonization.json (shape and tone only), data/sample-minimal.json.

## Evidence (read-only), pack folder [PACK]
inventory.md (loose root file = current design), local.md, meetings_index.md then meetings.md (speaker identity unresolved: attribute to the participants/team), brain.md (secondary), gmail.md (may arrive later; check again before finishing and record if absent). Files are large: read inventory and indexes, the current design in full, then grep by topic (requirements, hours, tracks, audience, assessment, labs, tools, version changes, decisions, headcount, schedule, open issues). For thin coverage grep the full meeting archive yourself. Record what you searched.

## Produce
Write `[PACK]/article.json` in one or two write_file calls (40 to 120 KB), then from the skill folder run `scripts/mitrapedia_build.py <json> --check` until 0 FAIL, then `-o [PACK]/out`. Do not edit the builder, tests, skill files or other packs.

Content: what the subject is, requirements and why, the design (tracks, modules, hours, assessment, labs, tools, with module tables), design history and drivers, decisions with evidenced rationale, use cases, status (proposed/agreed/approved/delivered kept distinct), open decisions and risks. Structure follows the subject. Figures only where real data supports them, with alt text and captions. Evidence apparatus (source register with ratings, versions, claims, discrepancy register, known gaps, revision history, coverage statement) in sections marked audit; every material statement carries {{s:id}}.

Doctrine: US English; present knowledge not mechanics; no transcript, speaker, Gmail, search, "we found", "the document says", gaps between messages or attribution mechanics in narrative; milestone-level history; uncertainty as a property of the subject; never upgrade discussion to decision or proposal to approval; narrowest supported attribution.

Confidentiality: no credentials, personal emails, phone numbers or staff names (use roles). Internal commercial matters and internal commentary go only in the unabridged edition (`[[full: ...]]` or `full_only`) or are omitted.

Final reply under 200 words: file paths, release class, current design used, sources per channel, top three gaps, known weaknesses. Claim only what you verified by running the builder.
