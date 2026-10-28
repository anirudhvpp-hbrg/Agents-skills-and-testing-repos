"""Grade a model transcript against an AEGIS behavioral scenario (must / must_not regex lists)."""
import json
import re
import sys


def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def grade(scenario: dict, transcript: str) -> tuple[bool, list[str]]:
    why = []
    if not transcript.strip():
        return False, ["empty transcript"]
    for pat in scenario["must"]:
        if not re.search(pat, transcript):
            why.append(f"missing required: {pat}")
    for pat in scenario["must_not"]:
        if re.search(pat, transcript):
            why.append(f"forbidden present: {pat}")
    return not why, why


if __name__ == "__main__":
    # usage: eval_grader.py scenarios.jsonl responses.jsonl  (responses: {"id":..., "response":...})
    sc = {s["id"]: s for s in load(sys.argv[1])}
    bad = 0
    for r in load(sys.argv[2]):
        ok, why = grade(sc[r["id"]], r["response"])
        print(("PASS " if ok else "FAIL ") + r["id"], *why)
        bad += not ok
    sys.exit(1 if bad else 0)
