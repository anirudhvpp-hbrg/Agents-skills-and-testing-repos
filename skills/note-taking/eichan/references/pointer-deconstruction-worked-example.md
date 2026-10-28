# A twelve-line configuration preset — What It Stands For

**Pointer class:** configuration document, single YAML file, 757 bytes, twelve lines. Identity and location are
held in the private source register, not in this note.
**Prepared:** 2026-10-23
**Note scope:** the whole file. Every field is accounted for in the coverage map. No part of the pointer was
skipped, and nothing outside the file is described as if it were inside it.

## 1. Verdict

This pointer is a four-field preset that tells an agent session how to think about note-taking. It names one
skill to load, describes that skill in a single sentence for a human reader, and carries an instruction block
that commands the agent to adopt a diagnostic stance rather than summarise. It is not a document that argues a
case; it is a switch with a personality attached. Its purpose is to convert a general-purpose session into a
particular kind of note-taking session, and its whole content is the four fields listed below. [OBSERVED]

## 2. Who it is for, and what it assumes

Two audiences read this file, and they read different fields. The loader inside Mitra Hermes reads it
programmatically to attach a skill and a behavioural instruction to a session. A person reads the description
line, usually in a list of available presets, to decide whether to invoke it. [INFERRED — the file does not
state its consumers; the two-audience structure follows from one field being prose and three being instructions]

What it assumes:

- The reader or loader already knows what a skill bundle is: a named package that bundles one or more skills
  with an instruction, invoked as a single command. [BACKGROUND]
- The value under `skills` names a skill that exists in the same installation. The file does not verify this and
  states no fallback. [OBSERVED as an absence]
- Something downstream will treat `instruction` as prompt text addressed to the agent, not as documentation for
  a human. [INFERRED from the imperative voice of that field]
- The user can read English and expects the preset to change behaviour, not to add data. [INFERRED]

## 3. Scope and boundaries

In scope for the file: naming the preset, selecting the skill, giving a one-line justification, and stating the
behavioural posture in imperative form.

Explicitly out of scope: the content of the skill itself, which lives in its own directory and is far larger
than this file; any version, author or date metadata; any list of the domains the preset is meant for; any
statement of what the preset will refuse to do.

Silently absent, which matters more than the explicit boundaries: there is no version field, so two
installations carrying different instructions would both present as the same preset [INFERRED]; no author or
maintainer field [OBSERVED as an absence]; no statement of which model, context size or tool set the instruction
assumes [OBSERVED as an absence]; and no description of what happens if the named skill is missing
[UNKNOWN / UNVERIFIED].

## 4. Structure and coverage map

The file has four top-level keys and no nesting beyond the skill list. The instruction value is a single long
block of prose wrapped across several lines by the YAML writer. [OBSERVED]

| Part of the pointer | What it does | Covered here | Depth | If not covered, why |
|---|---|---|---|---|
| `name` field | Gives the preset a short uppercase identity | Section 5 | Full | — |
| `skills` field | Lists the skill or skills to attach | Section 5 | Full | — |
| `description` field | Summarises the preset for a human chooser | Section 5 and 7 | Full | — |
| `instruction` field | States the behavioural posture the agent must adopt | Section 5 and 8 | Full | — |
| The referenced skill itself | The substance the preset points at | Not covered | Referenced only | It is a separate, much larger artefact; describing it here would blur the pointer and its target |
| Absent metadata (version, author, date) | — | Section 3 and Section 10 | Full | — |

## 5. Core content, explained for a first-time reader

A skill bundle is a short file that packages two things a session needs at its start: which skill or skills to
load, and a sentence or two about how to behave while using them. Think of a recipe card that does not contain
the recipe but tells the kitchen which book to open and which page-side manner to cook with. [BACKGROUND for the
definition; the file supplies the instance]

**The name field.** A short uppercase label, four letters long, that acts as the handle for the preset. It is the
string a person or a launcher uses to select this bundle. Its only job is to be short, memorable and unique
among the other bundles in the same folder. [OBSERVED for the value; INFERRED for the uniqueness requirement,
because three other bundles sit beside it in the same directory]

**The skills field.** A one-item list naming one skill. In this file the list has exactly one member,
which means the preset loads one skill and not a chain of them. The field is written as a list rather than a
scalar, which implies the format tolerates more than one skill per bundle. [OBSERVED for the single entry and
the list shape; INFERRED for the tolerance of multiple entries, which the file neither confirms nor exercises]

**The description field.** Three clauses that position the preset: it calls the engine adaptive and empirical,
it attributes the stance to a character from a Japanese sports story, and it claims three behaviours — it
diagnoses causality, it removes variance, and it adapts its structure to the domain while holding deterministic
conditional playbooks. This is a positioning statement written for a chooser deciding between presets, not a
specification. [OBSERVED as claims made by the file; the file offers no evidence for them, and they are not
treated here as established]

**The instruction field.** The operative part. It tells the agent to adopt the named cognitive engine, not to
summarise or passively record, to reject rigid templates in favour of domain-calibrated structure, and to hold
strict standards on five specific fronts: environmental baselines, behavioural mapping, a causal failure
taxonomy, ego-free internal audit, and deterministic conditional playbooks paired with small verification
drills. Read as a whole, the field is a prohibition list with one positive mandate: the agent must produce
judgement-bearing structure rather than prose about structure. [OBSERVED for the content, INFERRED for the
framing of the list as prohibitions plus one mandate]

## 6. Concept ledger

| Concept | First matters at | Plain definition | Concrete example | Why it matters here | Status |
|---|---|---|---|---|---|
| Skill bundle | The file's whole purpose | A short preset file that selects skills and adds an instruction, invoked as one command | This file: one skill, one instruction, one name | Without it the file is just YAML with opinions | BACKGROUND |
| YAML | The file format | A plain-text way of writing nested key and value pairs, indented rather than bracketed | Four top-level keys, one of them a list | Explains why the instruction is one long wrapped block | BACKGROUND |
| Skill | The second field | A packaged procedure an agent can load on demand: instructions, references and sometimes scripts | The skill named by the bundle | The bundle is useless without it; the pointer and its target are different objects | BACKGROUND |
| Instruction | The fourth field | Prompt text addressed to the agent, applied when the bundle is invoked | Adopt this engine, do not summarise, hold these five standards | It is the only field that changes behaviour | OBSERVED |
| Preset | The description's job | A named combination of skill plus instruction that a user can call again without retyping it | Invoking the bundle by its name instead of restating the stance | Explains why identity and description matter more than they look | INFERRED |
| Cognitive engine | The second sentence of the instruction | A named stance with its own rules for what counts as a good answer, rather than a topic or a tool | The diagnostic note-taking stance this bundle installs | It tells the reader that behaviour, not content, is being switched | OBSERVED as a term used; BACKGROUND for the general notion |
| Deterministic playbook | The description and the instruction | A written conditional: if this state holds, then take this action, with no discretion left to mood | A rule that says what to do when a measured value crosses a stated line | Named twice, which signals it is the load-bearing behaviour of the preset | OBSERVED |

## 7. Claims and evidence

| Claim (paraphrased) | What the pointer offers in support | Label | What would test it |
|---|---|---|---|
| The engine is adaptive and empirical | The adjective pair in the description, restated as behaviour in the instruction | OBSERVED as an assertion; no evidence in the file | Run the same session with and without the bundle on the same source material and compare the notes against a fixed rubric |
| It diagnoses causality rather than describing sequence | One clause of the description | OBSERVED as an assertion | Check finished notes for cause statements with stated mechanisms, not chronologies |
| It eliminates variance | One clause of the description | OBSERVED as an assertion, and the strongest of the four | Measure dispersion of output quality across repeated runs on identical inputs; the file gives no baseline |
| It adapts structure to the domain while staying deterministic | The description and the instruction together | OBSERVED as an assertion | Compare two notes from different domains for structural fit while checking that both obey the same conditional rules |
| The agent must not summarise or passively record | The first two sentences of the instruction | OBSERVED as a directive | Inspect output for summary-shaped paragraphs; a directive can be measured by compliance, not by intent |

The file makes no numerical claim anywhere, so no figure in this note is attributed to it. [OBSERVED]

## 8. Definitions, models and formulas

This pointer carries no quantitative content: no measurements, no thresholds, no formulas, and no numbers other
than the count of its own fields. It is a qualitative control file. That absence is itself a finding, because the
instruction that it carries demands strictness about environmental baselines, and the file supplies no baseline
of its own. [OBSERVED for the absence; INFERRED for the mismatch between the demanded standard and the file's
own content]

What the file does define, in structural terms, is a load path. Reading the four fields in order gives the
mechanics:

```text
bundle file  --name-->        selector handle used by a person or launcher
             --skills-->      which procedure to attach to the session
             --description--> one-line positioning shown to a chooser
             --instruction-->  behavioural posture applied to the session
                                    |
                                    v
                          session that thinks differently
```

Two consequences follow from that shape. First, the file can change behaviour without containing any of the
knowledge the behaviour operates on, because it delegates substance to the skill. Second, the file cannot fail
loudly: if the skill named in the list is missing, the bundle still parses, and the instruction still applies.
[INFERRED from the field structure; not stated anywhere in the file]

## 9. Assumptions, dependencies and preconditions

Relation to the artefact it points at: this bundle **depends_on** the one skill it names. The dependency is total — the
instruction alone changes tone, while the skill supplies the procedure that the tone governs. [INFERRED from the
field structure: one field names the skill, another addresses the agent]

- The named skill exists in the same installation and is loadable by the loader that reads this bundle.
  [OBSERVED as an unstated dependency]
- The loader treats the instruction field as prompt text rather than metadata. [INFERRED from its imperative
  phrasing]
- The invoking user wants diagnostic depth; the file offers no lighter mode. [INFERRED]
- The session has enough context budget for the skill body that this bundle pulls in. The bundle states no size
  expectation. [UNKNOWN / UNVERIFIED: the combined token cost of the bundle plus the skill was not measured
  here; a probe would load both and read the context accounting for the session]
- The bundle is read once at invocation rather than on every turn. [UNKNOWN / UNVERIFIED from the file]

## 10. Limitations, gaps and unknowns

Limitations that follow from what the file is:

1. It carries no version, so a changed instruction has no identifier. A reader cannot tell two revisions apart.
2. It carries no author or maintainer, so accountability for the stance is unnamed.
3. It states no failure mode. A missing or renamed skill is not described, and the description does not say what
   the user would see.
4. Its description is marketing-shaped: four behavioural claims, no evidence, and no scope limit. A chooser
   cannot tell which domains the preset suits.
5. It names a fictional character as a shorthand for a stance, which is efficient for insiders and opaque for
   everyone else.

Unknown register:

| Missing item | Why it matters | Probe that would settle it |
|---|---|---|
| Who wrote the bundle and when | Ownership and revision history of a behavioural control | Check file timestamps and the estate's change history for this directory |
| Whether the loader supports more than one skill per bundle | Decides whether this preset can be extended into a chain without editing the format | Read the loader that parses the skills list, or add a second entry in a scratch copy and observe |
| Whether the description is shown to users, and where | Decides whether the prose is interface copy or internal note | Trace the command that lists bundles and see which fields it prints |
| What happens when the named skill is absent | A silent no-op would leave a session thinking it is in a stance it never loaded | Rename the skill in a scratch copy and invoke the bundle |
| Whether the instruction is re-applied per turn or once per session | Explains drift in long sessions | Instrument two sessions of different length and compare instruction adherence |
| The token cost of bundle plus skill | Determines whether the preset is usable in small-context sessions | Load both and read the session's context accounting |

## 11. Provenance, status and reliability posture

Provenance: composed from one first-hand artefact (P), read in full; no published source (S), no informal channel
(U) and no outside material consulted for background; this note's own inference is marked (I) where it appears.
The source's identity appears only as a sealed reference, {{P:C5KC45RV}}, which resolves inside the author's system
and reads as nothing to anyone else.

The pointer is a local configuration file inside an installed agent profile, sitting in a directory of four
bundles. Its modification time is one day before this note, which is consistent with recent authoring but does
not establish who wrote it. [OBSERVED for the location and timestamp; UNKNOWN / UNVERIFIED for authorship]

Its status is current rather than superseded: it is the only bundle carrying this name in that directory.
[OBSERVED] Whether anything else in the estate depends on it is not established by the file itself
[UNKNOWN / UNVERIFIED: a search for the bundle name across the profile would settle it].

Reliability posture, stated factually and without a verdict on whether its position is right: every claim in
the description is unverifiable from the file; the instruction is checkable only by observing sessions that
use it; the file's own structure is fully checkable and is what this note reports.

## 12. Intended use, and the misreadings to prevent

Fit for: switching a session into a diagnostic note-taking stance by name, carrying the stance along with the
skill selection so that one command does both, and letting a chooser recognise the preset from one line.

Not fit for: documenting what the skill does — the skill does that itself; serving as a policy record, because
it has no owner, version or date; being quoted as evidence that the notes produced under it are good, because
the claims are the preset's own positioning.

Three misreadings a first reader is likely to make, and the sentence that prevents each:

1. Reading the description as a verified capability statement. It is positioning written to help someone choose
   a preset. The instruction is the operative content; the description is the shop window.
2. Reading the preset as self-contained. It is a pointer to a skill. Without that skill it is an instruction with
   nothing to instruct about.
3. Reading the emphasis on determinism as a guarantee of identical output. Determinism here is a demand on how
   findings are written — stated conditions and stated actions — not a promise that two sessions will agree.

Operational form, in the estate's conditional style:

IF a session must produce diagnostic notes rather than a summary, THEN invoke this bundle and check that the
named skill loaded, because a silent miss leaves only the instruction.
IF the notes must be auditable by someone else later, THEN record the bundle's content with the note, because the
file carries no version and cannot report which revision produced it.

## Appendix: Sources

Source count and standing: one first-hand artefact, read in full, no published or informal material used, and no
outside source consulted for background. The artefact is a configuration file of 757 bytes and twelve lines, last
modified one day before this note.

What the artefact is, in class terms: a preset that selects one skill and carries one instruction. What it is not:
a document with arguments, a data source, or a record of decisions.

Access method and limits: read in full as plain text, so no conversion or text-extraction step was involved and no
readability question arises. Nothing was verified by running the loader that consumes it, which is why every
statement about how the preset is consumed is marked as inferred rather than observed.

Withheld from this note, deliberately: the file's name, its location, the name of the skill it selects, and its
content hash. These identify an internal artefact and would tell a reader more about where this note came from
than about what it says. They are sealed behind the reference {{P:C5KC45RV}}, which resolves only with
the author's key.

Optional locators, for a reader with access to the register: the four fields occupy the whole file in the order
name, skills, description, instruction; the description runs to three wrapped lines; the instruction is a single
quoted block of five wrapped lines.
