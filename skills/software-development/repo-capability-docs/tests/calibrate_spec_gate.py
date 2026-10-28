"""calibrate_spec_gate.py — prove each of the eleven spec_gate checks can fail.

Copies tests/spec_gate_calibration.md to a temp dir once per gate, applies one targeted mutation, runs
spec_gate.py on the mutant, and asserts the target gate appears among the FAIL lines.

    python calibrate_spec_gate.py

Exit 0 when all eleven mutations are caught. Stdlib only.
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.join(os.path.dirname(HERE), "scripts", "spec_gate.py")
FIXTURE = os.path.join(HERE, "spec_gate_calibration.md")


def drop_env_rows(text, keep=170):
    lines = text.splitlines()
    out, kept = [], 0
    for line in lines:
        if re.match(r"^\|\s*FIXTURE_KEY_\d{3}\s*\|", line):
            kept += 1
            if kept > keep:
                continue
        out.append(line)
    return "\n".join(out)


MUTATIONS = [
    ("G1", "structure", lambda t: t.replace("## 12 — Regeneration", "### 12 — Regeneration")),
    ("G2", "depth", lambda t: t.replace(
        "- L6 EDGE CASES: missing payload raises ValidationError and writes nothing; priority 10 raises "
        "ValidationError; empty id raises ValidationError.",
        "- Edge behaviour is left to the implementer.")),
    ("G3", "enumeration", lambda t: t.replace("Two components. Queue:", "Two components and others. Queue:")),
    ("G4", "self-sufficiency", lambda t: t.replace(
        "## 3 — Data model", "## 3 — Data model\n\nSee https://example.com/schema for the queue design.")),
    ("G5", "evidence", lambda t: t.replace(
        "## 3 — Data model", "## 3 — Data model\n\nREAD: the queue never blocks under any load.")),
    ("G6", "matrix", lambda t: t.replace("Coverage: 100% of the fixture's areas are listed above.", "Coverage: partial.")),
    ("G7", "callable surface", lambda t: t.replace("| Callable | Kind |", "| Function | Kind |")),
    ("G8", "environment", lambda t: drop_env_rows(t)),
    ("G9", "drift", lambda t: t.replace("RESOLVED-CODE-WINS", "AGREED")),
    ("G10", "blind-run", lambda t: t.replace("Unresolved guesses: 0.", "Unresolved guesses: 2.")),
    ("G11", "discrimination", lambda t: re.sub(r"(?s)Discrimination:.*$", "The document is complete.", t)),
]


def run(path):
    p = subprocess.run([sys.executable, GATE, "--doc", path], capture_output=True, text=True)
    fails = [ln for ln in p.stdout.splitlines() if re.search(r"\sFAIL\s", ln)]
    return p.returncode, fails


def main():
    base = open(FIXTURE, encoding="utf-8").read()
    code, fails = run(FIXTURE)
    print(f"baseline: exit={code} fails={len(fails)}")
    if code != 0:
        print("baseline must pass before the calibration means anything")
        return 1

    ok = 0
    with tempfile.TemporaryDirectory() as tmp:
        for index, (gid, name, mutate) in enumerate(MUTATIONS, 1):
            mutant = os.path.join(tmp, f"mutant-{index}.md")
            open(mutant, "w", encoding="utf-8").write(mutate(base))
            code, fails = run(mutant)
            caught = any(ln.strip().startswith(gid) for ln in fails)
            ok += 1 if caught and code != 0 else 0
            print(f"{gid:<3} {name:<16} exit={code} caught={'yes' if caught else 'NO'} "
                  f"fails={[f.split()[0] for f in fails]}")
    print(f"\n{ok}/{len(MUTATIONS)} gates proven able to fail")
    return 0 if ok == len(MUTATIONS) else 1


if __name__ == "__main__":
    sys.exit(main())
