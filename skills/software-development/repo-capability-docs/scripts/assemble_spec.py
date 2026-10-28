#!/usr/bin/env python3
"""Assemble a mode-B specification from numbered part files and gate it for real.

The point of this script is that the gate output inside the document is produced by running the gate,
not typed by hand. Hand-copied gate lines are a claim; this is evidence.

usage:
  python assemble_spec.py --parts _docs/gym --out _docs/out-gym.md \
      --env-count 24 --min-matrix-rows 12 --min-mechanisms 9 \
      --delete-mechanism "### C3 Rollout collection"

Contract:
  * part files are concatenated in lexical order, so name them 01_a.md, 02_b.md, ...
    (a.md/b.md sorts wrong once you add a third part and the deletion heading disappears)
  * the draft must contain the literal placeholders {{GATE_OUTPUT}} and {{DELETION_OUTPUT}}
  * the gate runs twice: once on the whole document, once with one mechanism section removed
  * both outputs are embedded verbatim; leftover placeholders are an error, not a warning
  * exit 1 unless the main run passes every gate, so a wrapper script can stop a batch

Why the deletion run matters: a depth gate counts mechanisms but cannot tell which ones, so deleting a whole
mechanism leaves the count and every acceptance block intact and the gate still passes. Requiring a contiguous
C1..Cn id set plus a recorded deletion is what makes G2/G11 mean something.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC_GATE = HERE / "spec_gate.py"
COVERAGE = HERE / "capability_coverage.py"


def concat(parts_dir: Path) -> str:
    files = sorted(parts_dir.glob("*.md"))
    if not files:
        sys.exit(f"no part files under {parts_dir}")
    chunks = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        if not text.endswith("\n"):
            text += "\n"
        chunks.append(text)
    return "\n".join(chunks)


def run_gate(doc: Path, env_count, min_rows: int, min_mech: int) -> str:
    cmd = [sys.executable, str(SPEC_GATE), "--doc", str(doc),
           "--min-matrix-rows", str(min_rows), "--min-mechanisms", str(min_mech)]
    if env_count is not None:
        cmd += ["--env-count", str(env_count)]
    out = subprocess.run(cmd, capture_output=True, text=True)
    return (out.stdout + out.stderr).rstrip()


def strip_mechanism(text: str, heading: str) -> str:
    """Remove one '### Cn ...' section: its heading line up to the next heading of any level."""
    lines = text.splitlines()
    start = None
    for i, ln in enumerate(lines):
        if ln.strip().startswith(heading.strip()):
            start = i
            break
    if start is None:
        sys.exit(f"deletion heading not found: {heading!r}")
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if re.match(r"^#{2,3} ", lines[j]):
            end = j
            break
    return "\n".join(lines[:start] + lines[end:]) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--env-count", type=int, default=None)
    ap.add_argument("--min-matrix-rows", type=int, default=12)
    ap.add_argument("--min-mechanisms", type=int, default=1)
    ap.add_argument("--delete-mechanism", default=None,
                    help='heading of the section to remove for the discrimination run, e.g. "### C6 Loss machinery"')
    args = ap.parse_args()

    text = concat(args.parts)
    for ph in ("{{GATE_OUTPUT}}", "{{DELETION_OUTPUT}}"):
        if ph not in text:
            sys.exit(f"draft is missing the {ph} placeholder; the gate output must be embedded, not retyped")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # 1. main run, placeholders stubbed so the checker reads prose rather than a marker
        main_doc = td / "main.md"
        main_doc.write_text(text.replace("{{GATE_OUTPUT}}", "(gate output pending)")
                                .replace("{{DELETION_OUTPUT}}", "(deletion output pending)"),
                            encoding="utf-8")
        gate_out = run_gate(main_doc, args.env_count, args.min_matrix_rows, args.min_mechanisms)

        # 2. discrimination run, on the same stubbed body
        if args.delete_mechanism:
            variant = td / "variant.md"
            variant.write_text(strip_mechanism(main_doc.read_text(encoding="utf-8"), args.delete_mechanism),
                               encoding="utf-8")
            del_out = run_gate(variant, args.env_count, args.min_matrix_rows, args.min_mechanisms)
        else:
            del_out = ("no deletion run: pass --delete-mechanism with the heading of a section to remove\n"
                       "and re-run before claiming the gate discriminates.")

    final = text.replace("{{GATE_OUTPUT}}", gate_out).replace("{{DELETION_OUTPUT}}", del_out)
    if "{{" in final:
        i = final.index("{{")
        sys.exit("unresolved placeholder after substitution: " + final[i:i + 60])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(final, encoding="utf-8")

    print(f"document: {args.out}\nsize    : {len(final)} chars, {final.count(chr(10)) + 1} lines")
    print(gate_out.split("\n--- deletion variant ---")[0])
    if COVERAGE.exists():
        cov = subprocess.run([sys.executable, str(COVERAGE), "--doc", str(args.out), "--section", "0"],
                             capture_output=True, text=True)
        for ln in (cov.stdout + cov.stderr).splitlines():
            if "BUILDABLE" in ln or "weighted" in ln or "capabilities" in ln:
                print(ln)

    passed = len(re.findall(r"\bPASS\b", gate_out))
    return 0 if passed and "FAIL" not in gate_out else 1


if __name__ == "__main__":
    raise SystemExit(main())
