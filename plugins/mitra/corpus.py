"""Corpus: read the three source trees as law, capability and memory.

The symbiote does not copy these trees into the host. It reads them, extracts the *structure* that makes
them useful, and writes that structure where the host already looks: SOUL.md for law, skills/ for capability,
the MitraSQL provider for memory.

Three shapes exist, and each needs its own reader:

    codex        "1. Deep Capabilities"   rule tables: `DEL-001: Ambiguity Reframe (E1 — OWNER_RULEED)`
                                          plus per-domain CODEX.md prose with Operating Standards
    capability   "MITRA Memory/Index"     registry tables: `| `context.compile` | description | tags | R0 |`
                                          and capability-graph node files
    law          "MITRA/40 MITRA"         SOUL.md / AGENTS.md / USER.md: the operating constitution

Every read is bounded and fail-soft: a missing file yields nothing, never an exception. The corpus is 65 GB
on this machine; nothing here may walk it blindly.
"""

from __future__ import annotations

import hashlib
import logging
import os
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger("mitra_hermes.corpus")

# Bound every walk. A 37 GB tree with node_modules and archives must never be traversed wholesale.
MAX_FILES = 4000
MAX_BYTES = 3_000_000
TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".json", ".txt"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "dist", "build", ".obsidian", "private_evidence"}

RULE_ID = re.compile(r"\b([A-Z]{2,6}-\d{3})\b")
RULE_LINE = re.compile(r"^\s*[-*]?\s*\*?\*?([A-Z]{2,6}-\d{3})\*?\*?\s*[:\-–—]\s*(.+?)\s*$", re.MULTILINE)
CONFIDENCE = re.compile(r"\((E\d)\s*[—-]\s*([A-Z_]+)\)")
TABLE_ROW = re.compile(r"^\|\s*`?([a-z][a-z0-9_.]+)`?\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(R\d)\s*\|", re.MULTILINE)
HEADING = re.compile(r"^(#{2,3})\s+(.+?)\s*$", re.MULTILINE)


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:32]


@dataclass(frozen=True)
class Rule:
    """One operating rule from a codex, with its evidence class."""
    id: str
    text: str
    domain: str
    confidence: str = ""      # E1..E4
    status: str = ""          # OWNER_RULEED, INFERRED, PROPOSED_DEFAULT
    source: str = ""

    def to_skill_line(self) -> str:
        bits = [f"**{self.id}** {self.text}"]
        if self.confidence or self.status:
            bits.append(f"({self.confidence}{' — ' if self.status else ''}{self.status})".strip())
        return " ".join(bits)


@dataclass(frozen=True)
class Capability:
    """One declared capability: what the agent can do, and at what risk."""
    id: str
    description: str
    tags: tuple[str, ...] = ()
    risk: str = "R0"
    provider: str = ""
    family: str = ""

    def slug(self) -> str:
        return re.sub(r"[^a-z0-9]+", "-", self.id.lower()).strip("-")


@dataclass
class Corpus:
    """Everything extracted from the three trees."""
    rules: list[Rule] = field(default_factory=list)
    capabilities: list[Capability] = field(default_factory=list)
    standards: list[str] = field(default_factory=list)      # Operating Standards bullets
    laws: dict[str, str] = field(default_factory=dict)      # SOUL.md, AGENTS.md, USER.md text
    domains: list[str] = field(default_factory=list)
    sources: dict[str, dict[str, Any]] = field(default_factory=dict)

    def is_empty(self) -> bool:
        return not (self.rules or self.capabilities or self.laws)

    def summary(self) -> dict[str, Any]:
        return {"rules": len(self.rules), "capabilities": len(self.capabilities),
                "standards": len(self.standards), "laws": sorted(self.laws),
                "domains": len(self.domains), "sources": self.sources}


# --------------------------------------------------------------------------- walking

def _iter_docs(root: Path, budget: list[int], max_depth: int = 3) -> Iterable[Path]:
    """Text documents under `root`, bounded by BOTH files yielded and directories walked.

    Counting only yielded files does not bound the walk: the MITRA tree holds 110k files (28 GB) of which
    almost none are .md, so `os.walk` visits every directory and the traversal never reaches the budget.
    The depth cap and the directory budget are what make this terminate.
    """
    if not root.is_dir():
        return
    dirs_left = [max(200, budget[0])]
    base_parts = len(root.parts)
    for dirpath, dirnames, filenames in os.walk(root):
        if budget[0] <= 0 or dirs_left[0] <= 0:
            return
        depth = len(Path(dirpath).parts) - base_parts
        dirnames[:] = [d for d in dirnames
                       if d not in SKIP_DIRS and not d.startswith(".") and depth < max_depth]
        dirs_left[0] -= 1
        for name in filenames:
            if budget[0] <= 0:
                return
            p = Path(dirpath) / name
            if p.suffix.lower() not in TEXT_SUFFIXES:
                continue
            try:
                if p.stat().st_size > MAX_BYTES:
                    continue
            except OSError:
                continue
            budget[0] -= 1
            yield p


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


# --------------------------------------------------------------------------- codex

def read_codex(root: Path, corpus: Corpus, budget: list[int]) -> None:
    """Rules, standards and domains from a codex tree.

    Rules are recognised by their identifier, not by layout: every codex writes `DEL-001:` or `- **COM-004**:
    ...` and the evidence class is parenthesised after it. Anything that does not match that shape is prose,
    which is still useful as a domain heading and as an operating standard bullet.
    """
    found = 0
    for path in _iter_docs(root, budget):
        text = _read(path)
        if not text:
            continue
        domain = path.parent.name if path.parent != root else "codex"
        if path.name.lower().startswith("codex") and "domain:" in text.lower():
            m = re.search(r"\|\s*Domain:\s*([^|]+)\|", text)
            if m:
                domain = m.group(1).strip()
        elif path.parent != root:
            domain = path.parent.name

        for m in RULE_LINE.finditer(text):
            rule_id, rest = m.group(1), m.group(2).strip()
            conf = CONFIDENCE.search(rest)
            corpus.rules.append(Rule(
                id=rule_id, text=CONFIDENCE.sub("", rest).strip(" .;"), domain=domain,
                confidence=conf.group(1) if conf else "",
                status=conf.group(2) if conf else "",
                source=str(path)))
            found += 1

        if "operating standards" in text.lower():
            block = text.lower().split("operating standards", 1)[1][:2000]
            for line in block.splitlines():
                line = line.strip()
                if line.startswith(("-", "*")) and 8 < len(line) < 240:
                    bullet = line.lstrip("-* ").strip()
                    if bullet and bullet not in corpus.standards:
                        corpus.standards.append(bullet)

        # A "domain" is the codex's own domain label, not every heading in every document. Treating headings
        # as domains produced 1,466 of them — noise that would become 1,466 skills. Only the front-matter
        # Domain field and the directory name are real.
        if domain and domain not in corpus.domains and len(domain) < 60:
            corpus.domains.append(domain)

    corpus.sources[str(root)] = {"kind": "codex", "rules": found}


# --------------------------------------------------------------------------- capability

def read_capabilities(roots: list[Path], corpus: Corpus, budget: list[int]) -> None:
    """Registry rows and capability-graph nodes from the memory index."""
    for root in roots:
        if not root.is_dir():
            continue
        n = 0
        for path in _iter_docs(root, budget):
            text = _read(path)
            if not text:
                continue
            for m in TABLE_ROW.finditer(text):
                cid, desc, tags, risk = (g.strip() for g in m.groups())
                if not cid or "." not in cid:
                    continue
                tag_list = tuple(t.strip(" `") for t in re.split(r"[,;]", tags) if t.strip(" `"))
                corpus.capabilities.append(Capability(
                    id=cid, description=desc, tags=tag_list, risk=risk,
                    family=path.stem.replace("-", "_"), provider=""))
                n += 1
            # capability-graph nodes: a file per capability with `id:` / `description:`
            if "capability" in path.name.lower() and (text.lstrip().startswith("---") or "id:" in text[:400]):
                cid = re.search(r"^id:\s*['\"]?([a-z][a-z0-9_.]+)", text, re.MULTILINE)
                desc = re.search(r"^description:\s*['\"]?(.+)", text, re.MULTILINE)
                fam = re.search(r"^family:\s*['\"]?(.+)", text, re.MULTILINE)
                if cid:
                    corpus.capabilities.append(Capability(
                        id=cid.group(1), description=(desc.group(1).strip() if desc else ""),
                        family=(fam.group(1).strip() if fam else "")))
                    n += 1
        corpus.sources[str(root)] = {"kind": "capability", "rows": n}

    # de-duplicate by id, keeping the richest description
    best: dict[str, Capability] = {}
    for c in corpus.capabilities:
        cur = best.get(c.id)
        if cur is None or len(c.description) > len(cur.description):
            best[c.id] = c
    corpus.capabilities = sorted(best.values(), key=lambda c: c.id)


# --------------------------------------------------------------------------- law

def read_law(roots: list[Path], corpus: Corpus) -> None:
    """SOUL.md / AGENTS.md / USER.md — the constitution, read shallow and by name."""
    for root in roots:
        if not root.is_dir():
            continue
        for name in ("SOUL.md", "AGENTS.md", "USER.md", "MEMORY.md", "CAPABILITY.md"):
            for dirpath, dirnames, filenames in os.walk(root):
                dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
                if len(Path(dirpath).relative_to(root).parts) > 3:
                    dirnames[:] = []
                    continue
                if name in filenames:
                    text = _read(Path(dirpath) / name)
                    if text and len(text) > 40:
                        corpus.laws.setdefault(name, text[:20000])
                    break
        corpus.sources.setdefault(str(root), {}).update({"kind": "law", "laws": sorted(corpus.laws)})


# --------------------------------------------------------------------------- entry

def load(deep: str | Path | None = None, mitra: str | Path | None = None,
         memory: str | Path | None = None, *, max_files: int = MAX_FILES) -> Corpus:
    """Read all three trees. Any of them may be absent; the result is never None."""
    corpus = Corpus()
    budget = [max_files]
    deep_p = Path(deep) if deep else Path.home() / "Dropbox" / "1. Deep Capabilities"
    mitra_p = Path(mitra) if mitra else Path.home() / "Dropbox" / "MITRA"
    memory_p = Path(memory) if memory else Path.home() / "Dropbox" / "MITRA Memory"

    # Order matters: the capability registry is a handful of files and is the densest signal in the corpus,
    # so it is read before the codex, whose walk would otherwise spend the whole budget on prose.
    read_capabilities([memory_p / "Index"], corpus, budget)
    read_codex(deep_p, corpus, budget)
    read_capabilities([memory_p / "Index", mitra_p / "40 MITRA" / "50 Capabilities"], corpus, budget)
    read_law([mitra_p / "40 MITRA", memory_p / "1. MITRA", memory_p], corpus)

    logger.info("corpus: %s", corpus.summary())
    return corpus
