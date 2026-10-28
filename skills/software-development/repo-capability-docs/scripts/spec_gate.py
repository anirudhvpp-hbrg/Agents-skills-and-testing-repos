#!/usr/bin/env python3
"""spec_gate.py — fail-closed gate for a MODE B deep specification (see references/spec-deep-protocol-v2.md).

    python spec_gate.py --doc <one .md file> [--env-count 181] [--min-matrix-rows 20]

Eleven gates, exactly as the protocol numbers them. It checks that the structural promises a reader needs in
order to build from the document are kept; it does not judge prose quality.

G1  structure         sections 0..12 present
G2  depth             every mechanism subsection reaches L5 and names L6, with an expected result
G3  enumeration       no "etc.", "such as", "and others" where a closed set is possible
G4  self-sufficiency  no load-bearing URL outside the evidence section; no "see <file>" as payload
G5  evidence          no READ/RAN without an anchor; no UNKNOWN without a probe
G6  matrix            section 11 lists areas with legal statuses and claims full coverage
G7  callable surface  callable table, data-structure field table, state-machine transitions all present
G8  environment       section 6 carries the environment table at the baseline's size
G9  drift             section 9 carries a drift report whose rows each carry a verdict
G10 blind-run         section 12 states gap counts and unresolved = 0
G11 discrimination    a recorded deletion test that removed a mechanism and broke the document

Exit 1 if any gate fails. Stdlib only.
"""
import argparse
import os
import re
import sys

ANCHOR = re.compile(r"([\w][\w./\\-]*\.(?:py|ts|tsx|js|go|rs|java|rb|cs|kt|swift|toml|ini|cfg|json|ya?ml|sh|ps1|md|txt|tex|example))"
                    r"(?::(\d+))?")
STATUSES = ("SPECIFIED", "CONTRACT-ONLY", "UNKNOWN", "OUT-OF-SCOPE")
VERDICTS = ("RESOLVED-CODE-WINS", "RESOLVED-DOC-WINS", "UNRESOLVED-WITH-PROBE")
BANNED = ("etc.", "such as", "and others")
URL = re.compile(r"https?://\S+")
POINTER = re.compile(r"(?i)\bsee\b[^\n]{0,60}?\.(?:py|ts|tsx|js|json|ya?ml|toml|md|sql|proto)\b")
ENVROW = re.compile(r"(?m)^\|\s*`?([A-Z][A-Z0-9_]{3,})`?\s*\|")


def sections(blob):
    marks = [(m.start(), int(m.group(1))) for m in re.finditer(r"(?m)^##\s+(\d+)\b", blob)]
    out = {}
    for i, (pos, num) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(blob)
        out[num] = blob[pos:end]
    return out


def subsections(sec):
    marks = [(m.start(), m.group(1).strip()) for m in re.finditer(r"(?m)^###\s+(.+)$", sec)]
    out = []
    for i, (pos, title) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(sec)
        out.append((title, sec[pos:end]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--doc", required=True)
    ap.add_argument("--min-mechanisms", type=int, default=4)
    ap.add_argument("--min-matrix-rows", type=int, default=20)
    ap.add_argument("--env-count", type=int, default=181)
    a = ap.parse_args()

    path = os.path.abspath(a.doc)
    blob = open(path, encoding="utf-8", errors="ignore").read()
    sec = sections(blob)
    results = []

    def gate(gid, name, ok, detail):
        results.append((f"{gid} {name}", "PASS" if ok else "FAIL", detail))

    missing = [n for n in range(13) if n not in sec]
    gate("G1", "structure", not missing,
         f"{13 - len(missing)}/13 sections present" + (f"; missing {missing}" if missing else ""))

    mechs = subsections(sec.get(5, ""))
    thin = []
    for title, text in mechs:
        low = text.lower()
        if "l5" not in low and "acceptance" not in low:
            thin.append((title, "no acceptance block"))
        elif "l6" not in low and "edge case" not in low and "edge-case" not in low:
            thin.append((title, "no edge-case block"))
        elif not re.search(r"(?i)expected", text):
            thin.append((title, "acceptance without an expected result"))
    # mechanism identity: every mechanism carries an id, and each id group runs 1..n with no gap, so a
    # deleted mechanism cannot hide behind a smaller count.
    groups = {}
    unnamed = 0
    for title, _ in mechs:
        m = re.match(r"([A-Z])(\d+)\b", title.strip())
        if m:
            groups.setdefault(m.group(1), []).append(int(m.group(2)))
        else:
            unnamed += 1
    contiguous = bool(groups) and unnamed == 0 and all(
        sorted(v) == list(range(1, len(v) + 1)) for v in groups.values())
    missing_ids = [f"{k}{n}" for k, v in groups.items() for n in range(1, max(v) + 1) if n not in v]
    gate("G2", "depth", bool(mechs) and not thin and contiguous and len(mechs) >= a.min_mechanisms,
         f"{len(mechs) - len(thin)}/{len(mechs)} mechanisms at L5+L6"
         + ("" if len(mechs) >= a.min_mechanisms else f" (only {len(mechs)}, need >= {a.min_mechanisms})")
         + ("; ids contiguous" if contiguous else f"; mechanism ids not contiguous, missing {missing_ids[:6]}")
         + (f"; thin: {thin[:4]}" if thin else ""))

    hits = [(w, len(re.findall(re.escape(w), blob, re.I))) for w in BANNED]
    hits = [(w, n) for w, n in hits if n]
    gate("G3", "enumeration", not hits, "no vague-list markers" if not hits else f"found {hits}")

    outside = []
    for num, text in sec.items():
        if num == 9:
            continue
        outside += URL.findall(text)
    pointers = POINTER.findall(blob)
    gate("G4", "self-sufficiency", not outside and not pointers,
         f"{len(outside)} URL(s) outside the evidence section, {len(pointers)} pointer-as-payload"
         + (f"; first {outside[0][:60]}" if outside else ""))

    bad_read = [ln for ln in blob.splitlines()
                if re.search(r"\b(READ|RAN)\b", ln) and not ANCHOR.search(ln)
                and not re.search(r"(?i)\blabel", ln)
                # a verbatim gate report embedded as evidence names the label vocabulary; it is not a claim
                and not re.search(r"(?i)without (an )?anchor|without (a )?probe|gates passed", ln)]
    bad_unk = [ln for ln in blob.splitlines()
               if re.search(r"\bUNKNOWN\b", ln)
               and not re.search(r"(?i)(settle|probe|resolve by|would confirm)", ln)
               and not re.search(r"(?i)\blabel", ln)]
    gate("G5", "evidence", not bad_read and not bad_unk,
         f"{len(bad_read)} READ/RAN without anchor, {len(bad_unk)} UNKNOWN without probe")

    matrix = sec.get(11, "")
    rows = [ln for ln in matrix.splitlines() if ln.strip().startswith("|") and any(s in ln for s in STATUSES)]
    full = bool(re.search(r"(?i)(100\s?%|every (inventory )?area|all inventory areas)", matrix))
    gate("G6", "matrix", len(rows) >= a.min_matrix_rows and full,
         f"{len(rows)} area rows (need >= {a.min_matrix_rows}); coverage claim {'present' if full else 'missing'}")

    callables = sec.get(2, "")
    has_callable = bool(re.search(r"(?i)\|\s*callable\s*\|", callables)) and \
        bool(re.search(r"(?i)\|\s*signature\s*\|", callables))
    has_struct = bool(re.search(r"(?im)^\|\s*field\s*\|", blob)) or bool(re.search(r"(?i)data structure", blob))
    has_states = bool(re.search(r"(?i)state machine", sec.get(4, ""))) and \
        bool(re.search(r"(?i)transition", sec.get(4, "")))
    gate("G7", "callable surface", has_callable and has_struct and has_states,
         f"callable table={'yes' if has_callable else 'no'} field table={'yes' if has_struct else 'no'} "
         f"state machines={'yes' if has_states else 'no'}")

    envrows = ENVROW.findall(sec.get(6, ""))
    gate("G8", "environment", len(envrows) >= a.env_count,
         f"{len(envrows)} env rows in section 6 (need >= {a.env_count})")

    drift = sec.get(9, "")
    drows = [ln for ln in drift.splitlines() if ln.strip().startswith("|") and any(v in ln.upper() for v in VERDICTS)]
    gate("G9", "drift", len(drows) >= 1, f"{len(drows)} drift rows with a verdict")

    blind = sec.get(12, "")
    per_mech = len(re.findall(r"(?i)gaps?\s+(?:found|closed)?\s*[:=]?\s*\d+", blind))
    zero = bool(re.search(r"(?i)(unresolved|open)\s+(guesses?|gaps?)[^\n]{0,30}\b0\b", blind)) or \
        bool(re.search(r"(?i)(unresolved|open)\s+(guesses?|gaps?)\s*[:=]\s*0", blind))
    gate("G10", "blind-run", per_mech >= 1 and zero,
         f"{per_mech} gap count(s) stated, unresolved=0 {'stated' if zero else 'missing'}")

    disc = bool(re.search(r"(?i)discrimination", blob)) and bool(re.search(r"(?i)(delet|remov)\w*", blob)) \
        and bool(re.search(r"(?i)(unable|no longer|cannot|can ?not)\s+(\w+\s+){0,4}"
                           r"(enable|reproduce|build|describe|specify)", blob))
    gate("G11", "discrimination", disc,
         "deletion test recorded" if disc else "no recorded deletion test")

    print(f"document: {path}")
    print(f"size    : {len(blob)} chars, {blob.count(chr(10)) + 1} lines")
    print(f"sections: {sorted(sec)}")
    width = max(len(n) for n, _, _ in results)
    failed = 0
    for name, status, detail in results:
        if status == "FAIL":
            failed += 1
        print(f"{name:<{width}}  {status}  {detail}")
    print(f"\n{len(results) - failed}/{len(results)} gates passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
