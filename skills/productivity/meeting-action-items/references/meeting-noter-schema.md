# Intelligence-Grade Meeting Note Schema & Protocol

Adapted from the estate's `meeting-noter` specification (`Final/meeting-noter/SKILL.md`).

## Canonical Save Location
- `Downloads/Anirudh Obsidian/Ani/MeetingNotes/YYMMDD — [Call type / context] — [Strategic title].md`

## The Six-Part Document Structure

Every executive meeting note follows this non-negotiable format:

### 1. H1 Title
Format: `YYMMDD — [Call type / context] — [Strategic title]`
- `[Client Name] Call` for external client meetings.
- `Internal Sync` for internal alignment or review meetings.
- `[Name] Sync` when only one person is named and context is clear.

### 2. Meta-Information (bullets, no table)
```markdown
**Date:** DD-MMM-YYYY
**Duration:** (approximate if not exact)
**Participants + Power Map:**
- Name — Role, decision authority (decision-maker, influencer, dependent, aligned, resistant), strategic stake.
**Meeting type:** (Client call / Internal sync / Review / etc.)
**Location / platform:** (Virtual / In-person / Platform name)
```

### 3. 🏹 Meeting Core Focus
- Opening synthesis paragraph establishing the strategic purpose, primary tensions, and objectives.
- Explicitly answer: Why did this meeting happen? What was at stake? What is the **blast radius of failure**?
- 2–4 framing bullets capturing critical challenges or objectives with context.

### 4. 📜 Key Discussion Points
Organized as H3 headers prefixed with `📌 [Topic]`. For each topic:
1. Context paragraph explaining why the topic emerged and what was at stake.
2. Blend of prose narrative and scanable bullet points. Never use bullet-only walls.
3. Speaker attribution with neutral verbs (stated, emphasized, questioned, objected, cautioned).
4. Full capture of quantitative details (financials, percentages, headcount, dates).
5. Concludes with a standalone prose paragraph starting with `**Decision.**` stating the resolution, rationale, conditions, owner, and whether it represents an irreversible state change.

### 5. 👇 Action Items
- Bullet list only: `DD-MMM-YY (Owner): Specific, measurable deliverable with success criteria.`
- Nested bullets for blockers or dependencies.

### 6. ⏰ Follow-up Needed
- Unresolved issues and why they were deferred.
- Blockers and dependencies with owners.
- Senior escalations requiring immediate attention.
- Pre-work for the next meeting.

## Non-Negotiable Editorial Invariants
- **Evidence fidelity:** Zero speculation; never add external facts not present in the transcript.
- **No provenance language:** Never write \"according to the transcript\", \"as per the audio\", or timestamps like `[14:22]`. State facts directly.
- **Boardroom-ready tone:** Information-dense, active voice, zero filler.
