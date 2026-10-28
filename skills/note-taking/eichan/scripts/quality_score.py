#!/usr/bin/env python3
"""Quality score — four dimensions on a 0-1 scale, so "make it deeper" is a measurement, not a wish.

    verbosity        how much substance the note carries, relative to its own length and structure   bar 0.90
    readability      how easily a busy reader follows it (reuses the style metrics)                  bar 0.70
    explainability   how much it defines, illustrates and explains why                               bar 0.80
    source-of-truth  whether the note stands alone: labelled claims, no bare pointers, appendix      bar 1.00

Math is NOT part of this score. Formalisation is a judgement call per note: a quantitative subject earns
equations, a procedural or interpretive subject does not, and forcing a DAG onto ritual steps is a defect.
`--math` reports whether formalisation is present and whether the subject looks quantitative, and never fails a
note for the absence of an equation.

usage:
    python quality_score.py <note.md|dir> [--json] [--math]
exit 0 only when every file meets every bar.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from pathlib import Path

BARS = {"verbosity": 0.90, "readability": 0.70, "explainability": 0.80, "source_of_truth": 1.00}
WORDS_TARGET = 6000          # substance, not padding: a knowledge note earns 0.9 above roughly this size
FACTS_TARGET = 90            # distinct numbers and dates carrying the argument
DEFS_TARGET = 14
EXAMPLES_TARGET = 12
WHY_TARGET = 14
SECTIONS_PROSE = 0.85        # share of level-2 sections that carry prose

QUANT = re.compile(r"\b(equation|derivative|rate|probability|variance|budget|cost|latency|throughput|"
                   r"percentage|per cent|per cent|p\s*[<>=]|confidence interval|arithmetic)\b", re.I)
# A "fact" is a number carrying the unit or counted class that gives it meaning: "8 hours", "108 names",
# "43 triangles". The list below was engineering-only and could not see a humanities count at all -- "45 minutes"
# was invisible while "45 s" scored, and "108 names" scored nothing, so a correctly numbered ritual note read as
# having no facts. The units added after `tokens` are the classes this corpus actually counts with: time spans
# finer than an hour and coarser than a week, and the countable classes a Sanskrit-tradition note reasons with.
# The change is monotone -- it can only raise a facts count, never lower one.
NUMBER = re.compile(
    r"\b\d[\d,\.]*\s?(?:%|USD|GB|MB|KB|ms|s|hours|hour|days|weeks|learners|files|bytes|tokens"
    r"|minutes|minute|months|month|years|year|nights|night|seconds|second"
    r"|beads|rounds|repetitions|recitations|mantras|names|verses|chapters|books"
    r"|petals|triangles|avaranas|enclosures|tattvas|aksharas|kalas|nakshatras|grahas|houses|signs"
    r"|upacharas|services|steps|stages|streams|forms|bodies|worlds|times|people|households"
    r"|units|offerings|blanks|recipients|parts|nectars|tastes|places|leaves|ayanas|ritus|pakshas"
    r"|tithis|varas|yogas|karanas|manvantaras|yugas|senses|directions|schools|recensions"
    r"|emanations|attributes|functions|moves|strata|registers|schemes|cantos|aspects|qualities"
    r"|pairs|planes|modes|levels|texts|ages|vows|identities|sons|wives|kumaras|idols"
    r"|gunas|elements|vedas|puranas|upanishads|avatars|causes|generations|limbs"
    # Document units. A note about documents counts in words, slides, sections and files, and the list above
    # could not see any of them, so a pointer note with ninety measured counts scored as having almost no
    # facts. Same rationale as the humanities additions above: the natural unit of the subject must be
    # countable, or the measure reads a correctly numbered note as empty. Monotone: it can only raise a count.
    r"|words|word|slides|slide|sections|section|paragraphs|paragraph|headings|heading"
    r"|figures|figure|pages|page|cards|card|rows|row|tables|table|sources|source"
    r"|artefacts|artefact|copies|copy|references|reference|screenshots|screenshot|notes)"
    r"(?:\b|(?<=%))"
)
LABELS = re.compile(r"[\[(]\s*(observed|inferred|assumed|hypothesis|background|validated|operational|"
                    r"speculative|unknown|contradicted)", re.I)
POINTER = re.compile(r"(?im)^(see |refer to |as described in |for more, read )")
# The passive measure reuses the style contract's definition: prose sentences only, counted per sentence.
# Counting occurrences across the whole body charged a note for its own verbatim evidence tables and code
# blocks, which no author can rewrite without corrupting the record (heuristics B2, B3 — the gate's
# vocabulary must match the doctrine's, and §8.3 defines the measure over prose only).
PASSIVE_SENT = re.compile(
    r"\b(?:is|are|was|were|be|been|being|get|got|gets)\b\s+(?:\w+ly\s+)?"
    r"(?:\w+ed|\w+en|shown|made|done|given|taken|held|kept|found|built|sent|written|read|put|set|"
    r"chosen|drawn|known|seen|left|brought|thought)\b", re.IGNORECASE)
FILLER = re.compile(r"(?i)it should be noted|it is important to note|in order to|utilize|utilise|"
                    r"facilitate|prior to|in today's fast-paced")
SOURCE_SUBJECT = re.compile(
    r"\b(the|this|that)\s+(lecture|talk|article|survey|transcript|recording|report|audit|source|"
    r"document|paper|video|podcast|sheet|inventory|brief)\b", re.I)


def strip_front(text: str) -> str:
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            return text[end + 4:]
    return text


def prose_paragraphs(body: str) -> list[str]:
    out, buf, fence = [], [], False
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("```"):
            fence = not fence
            if buf: out.append(" ".join(buf)); buf = []
            continue
        if fence or not s or s.startswith(("|", "#", "$$", ">")) or s.startswith(("* ", "- ", "1. ")):
            if buf: out.append(" ".join(buf)); buf = []
            continue
        buf.append(s)
    if buf: out.append(" ".join(buf))
    return [p for p in out if len(p.split()) >= 8]


def sentences(paras: list[str]) -> list[str]:
    out = []
    for p in paras:
        for s in re.split(r"(?<=[.!?])\s+", p):
            if len(s.split()) >= 3:
                out.append(s)
    return out


def score(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8", errors="replace")
    body = strip_front(raw)
    paras = prose_paragraphs(body)
    sents = sentences(paras)
    lens = [len(s.split()) for s in sents] or [0]
    words = len(body.split())

    sections = re.findall(r"(?m)^##\s+([^\n]+)$", body)
    sec_bodies = re.split(r"(?m)^##\s+", body)[1:]
    with_prose = sum(1 for sb in sec_bodies if any(len(p.split()) >= 40 for p in prose_paragraphs(sb)))
    prose_cover = with_prose / max(len(sec_bodies), 1)

    facts = len(set(NUMBER.findall(body)))
    defs = len([r for r in re.findall(r"(?m)^\|.*\|$", body)])  # refined below by the definition table
    dm = re.search(r"(?im)^##[^\n]*(definitions|glossary|terms)[^\n]*$", body)
    if dm:
        blk = body[dm.end():]
        nxt = re.search(r"(?m)^##\s", blk)
        blk = blk[: nxt.start()] if nxt else blk
        defs = max(0, len([l for l in blk.splitlines() if l.strip().startswith("|")]) - 2)
    examples = len(re.findall(r"(?i)\bfor example\b|\bfor instance\b|\be\.g\.|worked example|constructed",
                              body))
    whys = len(re.findall(r"(?i)\bbecause\b|\bso that\b|\bwhich is why\b|\bthe reason\b", body))

    mean_sent = statistics.fmean(lens)
    long_share = sum(1 for n in lens if n > 30) / max(len(lens), 1)
    # Prose only, per sentence: tables, code and verbatim extracts carry the source's grammar, not the author's.
    passive = sum(1 for s in sents if PASSIVE_SENT.search(s))
    passive_share = min(1.0, passive / max(len(sents), 1))
    filler = len(FILLER.findall(" ".join(paras)))

    # --- the four dimensions -------------------------------------------------
    verbosity = (
        0.40 * min(1.0, words / WORDS_TARGET) +
        0.30 * min(1.0, prose_cover / SECTIONS_PROSE if SECTIONS_PROSE else 0) +
        0.20 * min(1.0, facts / FACTS_TARGET) +
        0.10 * min(1.0, len(sections) / 10)
    )
    sent_score = 1.0 if 15 <= mean_sent <= 20 else max(0.0, 1 - abs(mean_sent - 17.5) / 12)
    long_score = max(0.0, 1 - long_share / 0.25)
    pass_score = max(0.0, 1 - passive_share / 0.30)
    fill_score = max(0.0, 1 - filler / 6)
    readability = statistics.fmean([sent_score, long_score, pass_score, fill_score])
    explainability = statistics.fmean([
        min(1.0, defs / DEFS_TARGET),
        min(1.0, examples / EXAMPLES_TARGET),
        min(1.0, whys / WHY_TARGET),
        min(1.0, prose_cover / SECTIONS_PROSE),
    ])
    checks = {
        "claims labelled": len(LABELS.findall(body)) >= 6,
        "no bare pointers": not POINTER.search(body),
        "appendix present": bool(re.search(r"(?im)^#{1,3}\s*appendix", body)),
        "every section carries prose": prose_cover >= SECTIONS_PROSE,
        "sealed reference or explicit none": ("{{" in body) or bool(re.search(r"(?i)no source", body)),
    }
    source_of_truth = sum(checks.values()) / len(checks)

    quant_hits = len(set(m.group(0).lower() for m in QUANT.finditer(body)))
    has_math = ("$$" in body) or bool(re.search(r"```math", body))
    # A note is quantitative when it already argues with numbers, not when it happens to say "rate" once.
    subject_is_quant = bool(has_math) or (facts >= 25 and quant_hits >= 5)
    mermaid = bool(re.search(r"```mermaid", body))

    readings = {
        "note": path.name,
        "words": words,
        "sections": len(sections),
        "facts": facts,
        "definitions": defs,
        "examples": examples,
        "why_clauses": whys,
        "mean_sentence": round(mean_sent, 1),
        "verbosity": round(verbosity, 3),
        "readability": round(readability, 3),
        "explainability": round(explainability, 3),
        "source_of_truth": round(source_of_truth, 3),
        "mermaid": mermaid,
        "has_math": has_math,
        "subject_quantitative": subject_is_quant,
        "failed_checks": [k for k, v in checks.items() if not v],
    }
    body_no_appendix = re.split(r"(?im)^#{1,3}\s*appendix", body)[0]
    src_hits = len(SOURCE_SUBJECT.findall(body_no_appendix))
    readings["source_as_subject"] = src_hits
    readings["source_subject_share"] = round(src_hits / max(len(sents), 1), 3)

    fails = [f"{k} {readings[k]:.2f} < {BARS[k]:.2f}" for k in BARS if readings[k] < BARS[k]]
    if readings["source_subject_share"] > 0.03:
        fails.append(f"source is the grammatical subject in {src_hits} body sentences "
                     f"({readings['source_subject_share']:.1%}); a knowledge note states the subject, "
                     f"not what the source said")
    if subject_is_quant and not has_math:
        fails.append("subject looks quantitative and carries no formalisation (judgement call: confirm)")
    readings["fails"] = fails
    readings["ok"] = not [f for f in fails if "judgement call" not in f]
    return readings


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    targets: list[Path] = []
    for a in args:
        p = Path(a)
        targets.extend(sorted(p.rglob("*.md")) if p.is_dir() else [p])
    targets = [p for p in targets if "Support Folders" not in p.parts]
    rows = [score(p) for p in targets]
    if as_json:
        print(json.dumps({"bars": BARS, "results": rows}, indent=2))
        return 0 if all(r["ok"] for r in rows) else 1
    print(f"{'note':50} {'word':>5} {'verb':>5} {'read':>5} {'expl':>5} {'sot':>4} {'mer':>3} {'math':>4}")
    for r in rows:
        print(f"{r['note'][:50]:50} {r['words']:5d} {r['verbosity']:5.2f} {r['readability']:5.2f} "
              f"{r['explainability']:5.2f} {r['source_of_truth']:4.2f} {'yes' if r['mermaid'] else '-':>3} "
              f"{('eq' if r['has_math'] else '-') + ('*' if r['subject_quantitative'] else ''):>4} "
              f"{r['source_as_subject']:4d}"
              f"  {'ok' if r['ok'] else 'BELOW'}")
    below = [r for r in rows if not r["ok"]]
    for r in below:
        print(f"\n{r['note']}:")
        for f in r["fails"]:
            print("  -", f)
    print(f"\nbars: verbosity {BARS['verbosity']}, readability {BARS['readability']}, "
          f"explainability {BARS['explainability']}, source-of-truth {BARS['source_of_truth']}")
    print(f"{len(rows) - len(below)}/{len(rows)} notes meet every bar")
    return 0 if not below else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
