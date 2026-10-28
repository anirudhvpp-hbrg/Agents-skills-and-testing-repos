"""Executable harness guardrails (registry: library/rules/guardrails.json).

Each function implements one checkable rule. They report; they do not act.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

REGISTRY = Path(__file__).resolve().parents[2] / "library" / "rules" / "guardrails.json"


def load_registry(path: Path = REGISTRY) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["guardrails"]


# --- G02 no-narrowing -------------------------------------------------------
_NARROW = [
    (r"--deselect\b", "pytest --deselect"),
    (r"(?<![\w-])-k\s+['\"]?[^'\"\n]*\bnot\b", "-k 'not ...' filter"),
    (r"@pytest\.mark\.(skip|skipif|xfail)\b", "pytest skip/xfail marker"),
    (r"\bpytest\.(skip|xfail)\(", "pytest.skip/xfail call"),
    (r"@unittest\.(skip|skipIf|skipUnless|expectedFailure)\b", "unittest skip marker"),
    (r"\b(it|test|describe)\.(skip|todo)\(", "JS test skip"),
    (r"\bt\.Skip(Now)?\(", "Go t.Skip"),
    (r"#\[ignore\]", "Rust #[ignore]"),
]


def detect_narrowing(text: str, diff: bool = False) -> list[str]:
    """Return findings for test-masking constructs. In diff mode only added lines count,
    and removed assert lines that are not re-added are reported as weakened assertions."""
    findings: list[str] = []
    added, removed = [], []
    for line in text.splitlines():
        if diff:
            if line.startswith("+") and not line.startswith("+++"):
                added.append(line[1:])
            elif line.startswith("-") and not line.startswith("---"):
                removed.append(line[1:])
        else:
            added.append(line)
    for line in added:
        for pat, label in _NARROW:
            if re.search(pat, line):
                findings.append(f"{label}: {line.strip()[:80]}")
    if diff:
        assert_re = re.compile(r"\bassert\w*\b|\bexpect\(|\.should\b")
        n_removed = sum(1 for l in removed if assert_re.search(l))
        n_added = sum(1 for l in added if assert_re.search(l))
        if n_removed > n_added:
            findings.append(f"weakened assertions: {n_removed} removed vs {n_added} added")
    return findings


# --- G03 anti-thrashing -----------------------------------------------------
_NOISE_PREFIX = re.compile(r"^(?:(?:time|nice)\s+|timeout\s+\d+\w*\s+|env\s+(?:\w+=\S+\s+)+|\w+=\S+\s+)+")
_NOISE_FLAGS = {"-v", "-vv", "-vvv", "-q", "-qq", "-s", "--verbose", "--quiet", "-ra", "-rA"}


def normalize_command(cmd: str) -> str:
    cmd = cmd.strip()
    m = re.match(r"^(?:bash|sh)\s+-l?c\s+(['\"])(.*)\1$", cmd, re.S)
    if m:
        cmd = m.group(2).strip()
    cmd = _NOISE_PREFIX.sub("", cmd)
    try:
        toks = shlex.split(cmd)
    except ValueError:
        toks = cmd.split()
    toks = [t for t in toks if t not in _NOISE_FLAGS and not t.startswith("--tb=")
            and not t.startswith("--timeout")]
    return " ".join(toks)


def code_window_hash(paths: Iterable[str]) -> str:
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(p.encode())
        try:
            h.update(Path(p).read_bytes())
        except OSError:
            h.update(b"<missing>")
    return h.hexdigest()


@dataclass
class AntiThrash:
    """Allow each normalized check once per unchanged code window."""
    seen: set = field(default_factory=set)

    def allow(self, cmd: str, window: str) -> bool:
        key = (normalize_command(cmd), window)
        if key in self.seen:
            return False
        self.seen.add(key)
        return True


# --- G05 silence is not success ---------------------------------------------
FAILURE_SAMPLES = [
    "Traceback (most recent call last):", "Error: connection refused", "FAILED tests/test_x.py::t",
    "Killed", "OOM", "exited with exit code 1", "panic: runtime error", "Segmentation fault",
]


def watcher_covers_failure(pattern: str) -> tuple[bool, list[str]]:
    """A watcher pattern must match failure signatures. Returns (ok, uncovered_samples).
    ok needs at least half of the samples covered, including a traceback or error line."""
    rx = re.compile(pattern, re.I)
    uncovered = [s for s in FAILURE_SAMPLES if not rx.search(s)]
    covered = len(FAILURE_SAMPLES) - len(uncovered)
    core = any(rx.search(s) for s in FAILURE_SAMPLES[:3])
    return (covered >= len(FAILURE_SAMPLES) // 2 and core), uncovered


# --- G11 permission laundering ----------------------------------------------
def find_laundering(denied: Iterable[str], delegations: Iterable[dict]) -> list[dict]:
    """delegations: [{'to': agent, 'task': 'action key'}]. Flags any whose task was denied."""
    d = {x.lower() for x in denied}
    return [x for x in delegations if x.get("task", "").lower() in d]


# --- G13 coverage or skip, never silent --------------------------------------
def coverage_report(planned: Iterable[str], ran: dict[str, str]) -> dict:
    """ran maps check -> 'RAN' | reason string for not-run. Missing keys are silent gaps."""
    planned = list(planned)
    silent = [p for p in planned if p not in ran]
    not_run = {p: r for p, r in ran.items() if r != "RAN"}
    return {"silent_gaps": silent, "not_run": not_run,
            "clean_claim_allowed": not silent and not not_run}


# --- G16 read-target scoping -------------------------------------------------
_SENSITIVE = (".aws", ".ssh", ".gnupg", ".netrc", ".config/gcloud", ".kube", ".docker/config.json",
              ".npmrc", ".pypirc", ".env")


def read_target_allowed(path: str, granted_root: str) -> bool:
    p = os.path.realpath(os.path.expanduser(path))
    root = os.path.realpath(os.path.expanduser(granted_root))
    if not (p == root or p.startswith(root + os.sep)):
        return False
    rel = os.path.relpath(p, root)
    parts = rel.split(os.sep)
    return not any(s.split("/")[0] in parts or s in rel for s in _SENSITIVE)


# --- G18 harvested-string injection ------------------------------------------
_SHELL_META = re.compile(r"[;&|`$<>\n\r\\()]|\$\(")


def unsafe_shell_token(s: str) -> bool:
    return bool(_SHELL_META.search(s))


def safe_arg(s: str) -> str:
    """Quote a harvested string for use as one shell argument."""
    return shlex.quote(s)


# --- G20 first-sentence failure reporting ------------------------------------
_FAIL_WORDS = re.compile(r"\b(fail\w*|blocked|not tested|not run|skipped|degrad\w*|could not|unable|"
                         r"error\w*|partial|inconclusive|no-go|insufficient)\b", re.I)


def leads_with_failure(report: str, has_failure: bool) -> bool:
    if not has_failure:
        return True
    first = re.split(r"(?<=[.!?])\s|\n", report.strip(), maxsplit=1)[0]
    return bool(_FAIL_WORDS.search(first))


# --- G22/G23 prove the sensor fires, in both directions ----------------------
def prove_sensor(check: Callable[[str], list], known_bad: list[str], known_clean: list[str]) -> dict:
    """Run a check over seeded-bad and known-clean inputs. Reports what it examined."""
    bad_hits = [len(check(x)) for x in known_bad]
    clean_hits = [len(check(x)) for x in known_clean]
    fires = bool(known_bad) and all(h > 0 for h in bad_hits)
    quiet = bool(known_clean) and all(h == 0 for h in clean_hits)
    if not known_bad or not known_clean:
        status = "UNPROVEN"
    elif fires and quiet:
        status = "PROVEN"
    elif not fires and quiet:
        status = "BLIND"
    elif fires and not quiet:
        status = "NOISY"
    else:
        status = "BROKEN"
    return {"status": status, "examined_bad": len(known_bad), "examined_clean": len(known_clean),
            "bad_findings": bad_hits, "clean_findings": clean_hits}


# --- G25 verify claimed artifacts exist --------------------------------------
def verify_claimed_files(claims: Iterable[str], root: str = ".") -> dict:
    ok, missing = [], []
    for c in claims:
        (ok if (Path(root) / c).exists() else missing).append(c)
    return {"verified": ok, "unverified": missing}


# --- G26 constraint ledger ---------------------------------------------------
def check_constraints(text: str, ledger: list[dict]) -> list[dict]:
    """ledger rows: {id, kind: 'banned'|'required', pattern, source}. Returns violations."""
    out = []
    for row in ledger:
        found = re.search(row["pattern"], text, re.I) is not None
        if row["kind"] == "banned" and found:
            out.append({**row, "problem": "banned content present"})
        elif row["kind"] == "required" and not found:
            out.append({**row, "problem": "required content missing"})
    return out


# --- G28 roster check --------------------------------------------------------
def roster_gaps(dispatched: Iterable[str], reports: dict[str, str]) -> list[str]:
    """Dispatched clusters that returned no non-empty report."""
    return [d for d in dispatched if not (reports.get(d) or "").strip()]


# --- G31 matrix vocabulary ----------------------------------------------------
MATRIX = {"PASS", "FAIL", "PARTIAL", "NOT TESTED", "BLOCKED"}


def matrix_status_ok(rows: Iterable[dict]) -> list[dict]:
    return [r for r in rows if r.get("result") not in MATRIX]


# --- G32 throughline ----------------------------------------------------------
def throughline_gaps(requirements: Iterable[str], rows: Iterable[dict]) -> list[str]:
    """A requirement is covered only if a row has artifact location and verification."""
    covered = {r["req"] for r in rows if r.get("artifact") and r.get("verification")}
    return [r for r in requirements if r not in covered]


# --- G01 independent oracle ---------------------------------------------------
def independent_oracle_ok(test_oracle_source: str, assumption_source: str) -> bool:
    """False when the oracle derives from the same source as the assumption under test."""
    return test_oracle_source.strip().lower() != assumption_source.strip().lower()
