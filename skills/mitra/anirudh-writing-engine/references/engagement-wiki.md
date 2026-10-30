# Engagement wiki in one file

Use when he asks for a wiki, knowledge base, or "production-grade" write-up of one client engagement (first connect to current status) and wants it formatted, with diagrams, in his voice. He has rejected, in turn: shallow status pages, a multi-file Diataxis folder, and a single "plan". The shape that fits is a vault compiled inside ONE markdown file, with Mermaid, built from the program content itself.

## Shape (in this order)

0. Opening verdict section: the finding, numbered evidence with basis, the decision required, next steps as owner / action / timing, and any correction to earlier drafts.
1. Rules of the vault: layers (raw, compiled, schema, purpose), page header, link rules.
2. Purpose, then index of page stems.
3. How the voice was read (see below).
4. Picture: timeline, flow of how the design moved, a pie of requirement coverage.
5. Milestone pages, one per event, each with what happened, what was decided, what the design took, what stays open.
6. Source pages (what was opened, what was not), entity pages, concept pages, hub, cluster.
7. Requirements document (his 22-section requirements structure), then a program reference (modules, hours, artifacts, bands, use cases).
8. Reasoning section (his cognitive-engine steps), decision records with options tables, claim register, open contradictions.
9. Registers: requirement trace (ID, source time, status) and discovery items (ID, why, impact, who to ask).
10. Verification, not-opened list, limits, dated log.

Page header on every page: `type, title, domain, status, verified`. Sources are never quoted in the body or the header: they go in an appendix at the bottom (source pages, then a page-to-source map), because he ruled "ignore quoting sources, put it at the bottom". Keep the claim discipline without inline tags: say in plain words whether a statement was said in a call, is in a design file, or is our reading, and keep the claim register (claim, verdict, can it be relied on as agreed). A newer file is not an authority and a filename is not an approval; one question per claim: is there an approval instrument for it?

## Two versions from one build: internal and external

He asks for both. Build one enriched master, then derive two files by script, never by hand-editing twice.

- **Internal:** the full wiki. Sources move to Appendix A and B at the bottom; body keeps no tags. Keeps people's names, discovery and requirement IDs, decision records, gates, limits.
- **External (client-facing):** no sources, no source labels, no names of people from calls, no hashes, file clocks or byte counts, no internal calls, no voice section, no ADRs, no contradiction register, no correction notes. Keep: one-page verdict and the decisions needed from the client, design history, requirements understanding, the full program, how their original asks are reflected, confirmations needed with owners. Renumber the extracted sections to the new document's own numbering and sweep for stale `section N` references.
- Leak-check the external file in code (labels, `[[`, ID prefixes, person names, hashes, "transcript") and report the count. Flag the one judgement call to him: whether the client should see which of their asks are absent.

## Mitrapedia article (encyclopedia-style HTML)

When he asks for a "Wikipedia page" or "Mitrapedia" article, the vault shape above is the wrong output. Load the `mitrapedia` skill: it produces exactly ONE unabridged HTML (plain subject filename, internal context and citations kept, no second edition) from a JSON data file and one builder, with the evidence, discrepancy-register and release gates. Do not build an Unabridged/Shareable pair; he withdrew that design.

What still belongs here: the voice is neutral third person (lead, infobox, contents box, claim-based prose, no "this page", no first person), the brand is Mitrapedia not Wikipedia, and the internal frameworks used to produce the article are never named in it.

## Self-sufficiency (he will reject a wiki that needs another file)

Every code, acronym and legend must be explained inside the document.

1. Put a reader's guide and glossary before section 0: status words, every code scheme (session codes, module codes, use-case codes, priority, hour notation, register IDs), session shapes, program terms, domain terms, organisations and documents. Mark internal-only rows and strip them for the external file.
2. Do not invent expansions. If the sources never spell out an abbreviation (a client programme group name), the glossary says exactly that.
3. Expand each acronym at first use in running text (skip tables, headings and code fences), skipping any already expanded.
4. Open every section with a one-line "what this section is", and every requirements part with the question it answers.
5. Name collisions between your own codes and the program's (milestones M0-M8 versus modules M1-M7) are a defect: rename yours (MS0-MS8) and sweep link stems and titles.
6. Take program detail (module coverage, artifacts, learning objectives, use-case tables, rating bands, completion rules) from the design file's own text, not memory; recount sessions per track in code from the module rows.

## Build procedure

1. Write in parts (about 30-40 KB each) to the scratch dir; one `write_file` call per part. A single giant write is too large and `write_file` refuses to overwrite an existing file, so a revision goes to a new filename.
2. Assemble in Python and run the gates in code, not by assertion: header fields on every page, dangling `[[links]]`, backlink symmetry, section sign / dashes / banned words, balanced code fences, diagram count, placeholders all replaced.
3. Repair backlinks mechanically by appending the missing stem to the target page's Links line, then re-check.
4. Write the final file to Mitra Artifacts with a date prefix, asserting it does not already exist. A revision gets a `-v2` name; list which files it supersedes and leave them in place.
5. Put build scripts and fragments in files (a `build.py` plus fragment files), not in shell heredocs: a heredoc carrying nested quotes failed to parse, and a bulk string replace that injected a literal newline into a Python string broke the script. Patch scripts with the patch tool and rerun.

## Voice from Meeting Intelligence

Speaker labels in the transcripts are unreliable. Pick his lines by role (asking, restating, testing a structure, recommending), not by label, and say so. Report how many transcripts the voice reading rests on; do not claim a corpus-wide reading from one call. Moves that held: restate then ask to be corrected, test a borrowed structure against the new case, probe as-is to define to-be, count out loud, recommend with a stated limit.

## Pitfalls

- Before calling a number in a design file a defect, re-add the rows in code including every component the printed total names (capstone, shared session). A printed "specialization" figure that includes the capstone matches the rows; calling it wrong cost a retraction across several files.
- Page-key parsing by heading regex mistakes a section heading that starts with a hyphenated word (for example "Sign-off needs...") for a page stem and writes bogus links into it. Key pages by an explicit stem list, and recheck for dangling links after any automated repair.
- Replacing a banned word globally can leave a broken phrase ("leverage" as a noun becoming "lever"); grep the replaced phrases afterwards.
- When earlier drafts carry a retracted claim, state the retraction in the new file and name the stale files; do not delete them (deletions need his approval).
- Do not invent protocol payloads, mail, rosters or approvals; anything missing goes in the discovery register with who can say.
- A stated session or hour total must equal the sum of its own rows: a draft printed a track's session count that its module rows did not add up to. Recompute every stated count in code before it is printed, in the reference section and in any chart.
