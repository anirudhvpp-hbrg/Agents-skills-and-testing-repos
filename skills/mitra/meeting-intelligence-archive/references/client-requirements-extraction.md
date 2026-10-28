# Client requirements from the archive

Use for "go through the meeting folder and write the requirements on <client / practice / programme>". The output is a requirements note the owner will use to build a proposal. It is not a design and not a transcript summary.

## Procedure

1. **Find every meeting on the subject in the normalised layer.** Use one tight pattern and get counts per file:
   `rg -ic "<name>|<alt spelling>" normalized | sort`
   ASR spells names several ways ("IVT" for "iBT", "I power" for "iPower"), so add the variants. Do not add loose abbreviations like `IP`: they pull in noise.
2. **Sort the hits into primary and secondary.** The primary meeting is the one where the client's own people describe the business. It usually has the subject in its title and the highest line count. Every other hit is internal or L&D chatter: status, dependencies, risks.
3. **Read the primary meeting whole.** If terminal output truncates the middle, page it with `sed -n '/^HH:MM/,/^HH:MM/p'`. Requirements hide in the middle of the call.
4. **For secondary meetings, extract only the passages that mention the subject:** `rg -io ".{0,700}<name>.{0,700}" <file>`. Reading whole files wastes context on unrelated topics. Before a one-line mention goes into the status timeline, read 30 lines either side (`n=$(grep -n -i "<name>" f | cut -d: -f1); sed -n "$((n-30)),$((n+25))p" f`). A mention inside an argument about another programme is usually an example or precedent, not a status update on the subject. Summarising it as news is the error the owner then asks you to explain.
5. **Search memory and existing artifacts before writing.** `memory_search "<subject> proposal"` often finds the live request email, the client's own deck, or an earlier MITRA design doc under `Dropbox\MITRA Memory\artifacts\<subject>\`. The client's deck is usually the real requirement, and it lies outside the archive. Read it (`pdftotext -layout file.pdf -`; it is under `/mingw64/bin`) and cite it as a separate source.
6. **Write the note to `Mitra Artifacts` as `YYMMDD - <Subject> - Requirements.md`.**

## Note shape

0. Sources and trust: each source, what it gives, coverage (N files, date range), and the attribution status in one line.
1. Business context as the client described it: segments, client mix, what changed, why now.
2. The capability or problem gap, in the client's terms.
3. Requirements, split into three tables:
   - 3.1 **Stated by the client**: number, requirement, source.
   - 3.2 **Proposed by our side, not yet confirmed**: item, plus how the client reacted.
   - 3.3 **Constraints carried in from elsewhere**: tool rulings, delivery operations.
4. **Gaps between the client's own document and what they asked for on the call.** This is the most valuable table; clients' decks routinely omit asks they made in person.
5. Open questions that no transcript answers.
6. A dated status timeline from the secondary meetings, then the risks.
7. Related material, plus corrections to any earlier artifact.

## Rules

- **Separate what the client stated from what we proposed.** In a discovery call our side pitches formats: cadence, hands-on ratio, assessment levels, tracks. The client nodding along is not a requirement. Label these as proposed and record the client's actual reaction (accepted, questioned, pushed back). Earlier artifacts commonly mislabel them as client-specified.
- **Name roles, not people, from an unresolved transcript.** Write "the business side" or "the client", identified from what was said, and state that inference in the sources section. A name inferred because someone was addressed ("Vivek, you had a question?") is still context, not attribution.
- **Check any earlier design doc on the subject against the transcript.** Report its errors in one paragraph rather than silently reusing it.
- **Apply the owner's standing client-tool rulings** (for PwC: ChatPwC and Copilot Chat only, no Copilot inside Office apps) as constraints, even when a transcript mentions the excluded tool.
- **Mark any link you inferred, together with its evidence.** If you tie a transcript remark to a document, for example "the deck they sent", but nobody names it in the call, say it is inferred and give the basis, such as the email timestamp against the call time.
- **A client-shareable version is a different document, not a copy of the internal note.** Drop the status timeline, escalations, internal risks (including our own capability gaps), transcript and attribution notes, and every individual's name. Keep context, the gap, the client's own architecture, the requirements tagged by source ("your deck" / "<date> discussion"), the proposed additions labelled as proposals, the delivery model as discussed, the boundaries, and a confirm list. Leave dates and commercials out unless the owner gave them. Build it with the `upgrad-client-html` skill.
- **Put the verdict first in the reply:** the few requirements that matter, the gap, the status. Then give the file path.
