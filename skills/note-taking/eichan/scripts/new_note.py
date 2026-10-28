#!/usr/bin/env python3
"""New note — start every note inside the format instead of retrofitting it.

Writes a compliant skeleton into the knowledge base, initialises its source register, and reports which gates
already fail (some always will on an empty skeleton; that is the work remaining, not an error).

usage:
    python new_note.py --kind pointer --id <slug> --title "What this note is"
    python new_note.py --kind diagnostic --id <slug> --title "..."
    python new_note.py --kind forensic --id <slug> --title "..."
    python new_note.py --kind memo --id <slug> --title "..."
    options: --date YYYY-MM-DD  --kb <path>  --no-register  --quiet

The file lands in <kb>/notes/<date>-<KIND>-<slug>.md; the register in <kb>/registers/ under the same stem.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

KB_DEFAULT = Path(os.environ.get("MITRA_KB") or
                  "C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/0.  AP Knowledge Base")
HERE = Path(__file__).resolve().parent

HEADER = """# {title}

**Note id:** `{note_id}`
**Kind:** {kind}
**Prepared:** {day}
**Coverage:** every part accounted for below; nothing silently skipped.

Provenance: composed from {n} first-hand artefacts (P), 0 published sources (S), 0 informal channels (U), plus
this note's own inference (I). Source identities appear only as sealed references, which open inside the author's
system and read as noise elsewhere. Register: `{note_id}`.
"""

POINTER = """## 1. Verdict
What this pointer is, what it argues or provides, what it is for, and its state — one paragraph.

## 2. Who it is for, and what it assumes
Audience; prior knowledge, access and authority assumed. Label each assumption.

## 3. Scope and boundaries
Covered, explicitly excluded, silently missing (INFERRED), deferred elsewhere.

## 4. Structure and coverage map

| Part of the pointer | What it does | Covered here | Depth | If not covered, why |
|---|---|---|---|---|
|  |  |  |  |  |

## 5. Core content, explained for a first-time reader
Plain statement, then the mechanism, then one concrete example. Chunk long pointers and say where a chunk ends.

## 6. Concept ledger

| Concept | First matters at | Plain definition | Concrete example | Why it matters here | Status |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 7. Claims and evidence

| Claim (paraphrased) | What the pointer offers in support | Label | What would test it |
|---|---|---|---|
|  |  |  |  |

## 8. Definitions, models and formulas, with worked examples
Plain language first, notation second if the pointer uses it; a worked example for every calculation.

## 9. Assumptions, dependencies and preconditions
What must be true for the content to hold, each labelled.

## 10. Limitations, gaps and unknowns

| Missing item | Why it matters | Probe that would settle it |
|---|---|---|
|  |  |  |

## 11. Provenance, status and reliability posture
What kind of artefact, produced by whom, when, at which version, superseded or current. Describe, do not trust.

## 12. Intended use, and the misreadings to prevent
Fit for; not fit for; the specific misreadings a first reader would make — and the sentence preventing each.

IF a reader needs the source's name to understand a claim, THEN the claim is under-explained: fix the explanation,
not the seal.

## Appendix: Sources
Class and count of artefacts read, standing of each, access method and extraction limits, what could not be
accessed, one sentence naming what was withheld and why with the register reference. No new claims.
"""

DIAGNOSTIC = """## 1. Executive Summary and Core Invariants
Verdict first: the operational state, the root-cause friction, the bottom line. Then a baseline/observed/target table.

## 2. System Topology and Relational Node Graph
Mermaid diagram of components, boundaries or failure cascades, then the declared relations (depends_on,
implements, refines).

## 3. Mathematical Formalisation and Structural Causal Model

| Symbol | Variable | Data type | Unit | Support | Operational meaning |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

Governing equations, then sensitivity and kill conditions.

## 4. Deep Forensic Deconstruction
Inlined code, configuration, contract terms or verbatim structure — never a pointer.

## 5. Operational Lessons and False Assumptions Ruled Out
What was believed, what the evidence showed, what changed.

## 6. Deterministic Action Runbook and Verification Drills
IF-THEN trees and a micro-drill with a pass/fail assertion.

## 7. What Was Not Checked
The honest register: what was not read, not run, not measured, and what that costs.

## Appendix: Sources
Class and count, standing, access limits, what was withheld and why with the register reference.
"""

FORENSIC = """## 1. Verdict and Operational Reality
Sentence one carries the numbers and the bottom-line state.

## 2. Forensic Narrative and Causal Background
Why the system, files or figures were in that state before anything ran.

## 3. Itemized Operations and Cryptographic Invariants
Per-item tables with counts, byte totals and hashes; totals reconciled against the source.

## 4. Forward Governance and Deterministic Rollback
Exact commands, named owners, deadline timestamps, the reverse path.

## 5. What Was Not Checked
Unverified items and the probe for each.

## Appendix: Sources
Class and count, standing, access limits, what was withheld and why with the register reference.
"""

MEMO = """## 1. The Point
One paragraph. Decide or report, no preamble.

## 2. What It Rests On
The evidence behind the point, labelled OBSERVED / INFERRED / BACKGROUND / UNKNOWN.

## 3. What To Do
The decision or next action, with an owner and a date where either exists.

## 4. What Is Uncertain
Open items and what would settle each.

## Appendix: Sources
Class and count, standing, access limits, what was withheld and why with the register reference.
"""

KNOWLEDGE = """## 1. Verdict
What this note establishes, in one paragraph, and why it was worth writing down.

## 2. Context and definitions
The situation the subject sits in, then every term a newcomer needs, defined here rather than assumed.

| Term | Plain definition | Concrete example | Why it matters here |
|---|---|---|---|
|  |  |  |  |

## 3. How it works
Mechanism, step by step, in the order it actually happens. Plain statement, then the moving part.

## 4. Worked example
One instance carried end to end with the real figures the source gives; a constructed example is labelled as
constructed and uses round numbers.

## 5. Claims and evidence

| Claim (paraphrased) | What supports it | Label | What would test it |
|---|---|---|---|
|  |  |  |  |

## 6. What is uncertain, and what was not checked

| Item | Why it matters | Probe that would settle it |
|---|---|---|
|  |  |  |

## 7. How to apply it

IF the situation is <detectable condition>, THEN do <specific action>, BECAUSE <the mechanism above>.
IF it is not, THEN <what to do instead>.

## Appendix: Sources
Class and count, standing, access limits, what was withheld and why with the register reference.
"""

BODIES = {"pointer": POINTER, "diagnostic": DIAGNOSTIC, "forensic": FORENSIC,
         "memo": MEMO, "knowledge": KNOWLEDGE}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", required=True, choices=sorted(BODIES))
    ap.add_argument("--id", required=True, dest="slug")
    ap.add_argument("--title", required=True)
    ap.add_argument("--date", default=date.today().isoformat())
    ap.add_argument("--kb", default=str(KB_DEFAULT))
    ap.add_argument("--no-register", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)

    kb = Path(a.kb)
    notes = kb / "Final Notes"
    notes.mkdir(parents=True, exist_ok=True)
    stem = f"{a.date}-{a.kind.upper()}-{a.slug}"
    path = notes / f"{stem}.md"
    if path.exists():
        sys.exit(f"ERROR: {path} already exists; revise it instead of forking")

    body = HEADER.format(title=a.title, note_id=stem, kind=a.kind, day=a.date, n=0) + "\n" + BODIES[a.kind]
    path.write_text(body, encoding="utf-8")

    if not a.no_register:
        subprocess.run([sys.executable, str(HERE / "source_register.py"), "init", stem,
                        "--title", a.title], check=False,
                       stdout=subprocess.DEVNULL if a.quiet else None)

    if not a.quiet:
        print(f"created {path}")
        print(f"register {stem}" + ("" if a.no_register else " (initialised)"))
        print("next: register each source as you read it ->  source_register.py add ... "
              "then paste the printed {{P:...}} token into the note")
        res = subprocess.run([sys.executable, str(HERE / "audit_note_invariants.py"), str(path)],
                             capture_output=True, text=True)
        failing = [ln.split("] ", 1)[1] for ln in res.stdout.splitlines() if ln.startswith("[FAIL]")]
        print(f"gates failing on the empty skeleton: {len(failing)}")
        for f in failing:
            print(f"  - {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
