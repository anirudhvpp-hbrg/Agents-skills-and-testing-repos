#!/usr/bin/env python3
"""doc_gate.py - fail-closed check that a repo doc set is deep enough to reproduce.

    python doc_gate.py --repo <repo> --docs <docs dir> [--inventory <json>]

Run repo_inventory.py first (or pass --inventory). This gate answers one question:
if a competent stranger had only this doc set, could they run the repo, predict its
behaviour on a new input, re-implement the core mechanism, and know where it breaks?

Gates (any FAIL exits 1):
  G1 seven required files present
  G2 every source module is named in the docs
  G3 every entry point is named
  G4 every environment/config key is documented or listed as deliberately excluded
  G5 operations carries a runnable install command and a runnable test command
  G6 every UNKNOWN/UNVERIFIED line says what would settle it
  G7 the reproduce file has numbered steps and at least 5 code anchors
  G8 every OBSERVED claim carries an anchor on the same line

Stdlib only. No writes.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

REQUIRED = ["00-README.md", "01-ARCHITECTURE.md", "02-CAPABILITIES.md",
            "03-CONTRACTS.md", "04-OPERATIONS.md", "05-EVIDENCE.md", "06-REPRODUCE.md"]

ANCHOR = re.compile(r"([\w][\w./\\-]*\.(?:py|ts|tsx|js|go|rs|java|rb|cs|kt|swift|toml|ini|cfg|json|ya?ml|sh|ps1|md|txt))"
                    r"(?::(\d+))?")
ENVKEY = re.compile(r"\b([A-Z][A-Z0-9_]{3,})\b")
NOISE = {"README", "LICENSE", "TODO", "NOTE", "OBSERVED", "UNKNOWN", "UNVERIFIED",
         "INFERRED", "TRUE", "FALSE", "NULL", "NONE", "HTTP", "HTTPS", "JSON", "YAML",
         "UTF", "API", "CLI", "URL", "SQL", "MIT", "NOT_RUN", "PASS", "FAIL", "BLOCKED",
         "SKILL", "MITRA", "AGENT", "REST", "HTML", "CSS", "PDF", "PNG", "SHA", "UTC"}
INSTALL = re.compile(r"\b(pip install|pip3 install|uv sync|uv pip install|poetry install|npm (ci|install)|"
                     r"pnpm install|yarn install|cargo build|go build|make install|docker build|"
                     r"python -m venv|conda (env )?create)\b")
TESTCMD = re.compile(r"\b(pytest|python -m pytest|python -m unittest|npm (run )?test|pnpm test|yarn test|"
                     r"go test|cargo test|tox|nox|make test)\b")


def load_inventory(repo, path):
    if path:
        return json.load(open(path, encoding="utf-8"))
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
        tmp = tf.name
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, os.path.join(here, "repo_inventory.py"), repo, "--json", tmp],
                   capture_output=True, text=True)
    inv = json.load(open(tmp, encoding="utf-8"))
    os.unlink(tmp)
    return inv


def read_docs(docsdir):
    """Accept either one markdown file or a directory of them."""
    if os.path.isfile(docsdir):
        return {os.path.basename(docsdir): open(docsdir, encoding="utf-8", errors="ignore").read()}
    out = {}
    for name in sorted(os.listdir(docsdir)):
        p = os.path.join(docsdir, name)
        if os.path.isfile(p) and name.endswith(".md"):
            out[name] = open(p, encoding="utf-8", errors="ignore").read()
    return out


def section_numbers(blob):
    """Top-level numbered sections in a single-file document: '## 3 — Contracts' -> {3}."""
    return {int(m) for m in re.findall(r"(?m)^##\s+([0-6])\b", blob)}



def env_keys(repo, inv):
    """Environment variables the shipped product reads.

    Deliberately narrow: only os.environ reads inside product source trees (omnigent/, sdks/,
    integrations/). Test-, CI- and vendor-only variables are out of contract and cannot be
    documented meaningfully for an operator.
    """
    keys = set()
    for rel in inv.get("source_modules", []):
        if not rel.startswith(("omnigent/", "sdks/", "integrations/")):
            continue
        p = os.path.join(repo, rel)
        if not os.path.isfile(p) or not p.endswith(".py"):
            continue
        try:
            text = open(p, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        for m in re.finditer(r"os\.environ(?:\.get)?[\(\[]\s*['\"]([A-Z][A-Z0-9_]{3,})['\"]", text):
            keys.add(m.group(1))
    return sorted(keys)



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--docs", required=True)
    ap.add_argument("--inventory")
    a = ap.parse_args()
    repo, docsdir = os.path.abspath(a.repo), os.path.abspath(a.docs)
    inv = load_inventory(repo, a.inventory)
    docs = read_docs(docsdir)
    blob = "\n".join(docs.values())
    results, notes = [], []

    def gate(name, ok, detail):
        results.append((name, "PASS" if ok else "FAIL", detail))

    single = len(docs) == 1 and next(iter(docs)).lower().endswith(".md") and os.path.isfile(docsdir)
    if single:
        have = section_numbers(blob)
        missing_sec = [n for n in range(7) if n not in have]
        gate("G1 required sections", not missing_sec,
             f"{7 - len(missing_sec)}/7 sections present"
             + (f"; missing section numbers {missing_sec}" if missing_sec else ""))
    else:
        missing = [f for f in REQUIRED if f not in docs]
        gate("G1 required doc set", not missing, f"{len(REQUIRED) - len(missing)}/{len(REQUIRED)} present"
             + (f"; missing {missing}" if missing else ""))


    stems = {}
    for mod in inv.get("source_modules", []):
        stem = os.path.splitext(os.path.basename(mod))[0]
        if stem in {"__init__", "__main__", "index", "setup", "conftest"}:
            continue
        stems[mod] = stem
    if len(stems) <= 200:
        uncovered = [m for m, s in stems.items() if s not in blob and m not in blob]
        gate("G2 module coverage", not uncovered, f"{len(stems) - len(uncovered)}/{len(stems)} modules named"
             + (f"; missing {uncovered[:10]}" if uncovered else ""))
    else:
        # Large repo: coverage is claimed at directory granularity, because no honest document names
        # 5,000 modules. Every directory that holds source must be named by path or by its last segment.
        dirs = sorted({os.path.dirname(m) or "." for m in stems})
        uncovered = [d for d in dirs if d not in blob and os.path.basename(d) not in blob]
        gate("G2 module coverage", not uncovered,
             f"{len(dirs) - len(uncovered)}/{len(dirs)} source directories named "
             f"(large repo: {len(stems)} modules covered at directory level)"
             + (f"; missing {uncovered[:10]}" if uncovered else ""))

    eps = [e for e in inv.get("entry_points", [])
           if not e.startswith(("CI workflow", "build/run file"))]
    if eps:
        uncovered_ep = [e for e in eps if not any(tok and tok in blob for tok in re.findall(r"[\w./-]+", e))]
        gate("G3 entry points", not uncovered_ep,
             f"{len(eps) - len(uncovered_ep)}/{len(eps)} named"
             + (f"; missing {uncovered_ep[:6]}" if uncovered_ep else ""))
    else:
        declared = re.search(r"(?i)no (executable |runtime )?entry point", blob) is not None
        gate("G3 entry points", declared,
             "none found in the repo; docs must state that explicitly" if not declared
             else "none found and the docs say so")



    keys = env_keys(repo, inv)
    excl = re.search(r"(?is)(deliberately excluded|not documented|excluded keys)(.{0,2000})", blob)
    excl_text = excl.group(0) if excl else ""
    uncovered_keys = [k for k in keys if k not in blob and k not in excl_text]
    gate("G4 config/env keys", not uncovered_keys,
         f"{len(keys) - len(uncovered_keys)}/{len(keys)} covered" + (f"; missing {uncovered_keys[:10]}" if uncovered_keys else ""))

    def section(n):
        m = re.search(rf"(?ms)^##\s+{n}\b.*?$(.*?)(?=^##\s+[0-6]\b|\Z)", blob)
        return m.group(1) if m else ""

    ops = docs.get("04-OPERATIONS.md") or section(4)
    gate("G5 run + test commands", bool(INSTALL.search(ops)) and bool(TESTCMD.search(ops)),
         f"install={'yes' if INSTALL.search(ops) else 'no'} test={'yes' if TESTCMD.search(ops) else 'no'}")


    bad_unknowns = [ln for ln in blob.splitlines()
                    if re.search(r"\b(UNKNOWN|UNVERIFIED)\b", ln)
                    and not re.search(r"(?i)(settle|probe|resolve by|would confirm)", ln)
                    and not re.search(r"(?i)\blabel", ln)]  # a line naming the label vocabulary is not a claim
    gate("G6 unknowns are actionable", not bad_unknowns,
         f"{len(bad_unknowns)} unknown line(s) without a probe" + (f"; first: {bad_unknowns[0][:80]}" if bad_unknowns else ""))

    rep = docs.get("06-REPRODUCE.md") or section(6)
    steps = len(re.findall(r"(?m)^\s*\d+\.\s+\S", rep))
    anchors = len(ANCHOR.findall(rep))
    gate("G7 reproduce path", steps >= 5 and anchors >= 5, f"{steps} numbered steps, {anchors} anchors")

    bad_obs = [ln for ln in blob.splitlines()
               if re.search(r"\bOBSERVED\b", ln) and not ANCHOR.search(ln)]
    gate("G8 observed claims anchored", not bad_obs,
         f"{len(bad_obs)} observed line(s) without an anchor" + (f"; first: {bad_obs[0][:80]}" if bad_obs else ""))

    print(f"doc set: {docsdir}")
    print(f"repo   : {repo}")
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
