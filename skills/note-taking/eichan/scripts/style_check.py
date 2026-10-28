#!/usr/bin/env python3
"""Style check — is this note written the way the owner reads: short sentences, active voice, plain words?

Verbosity and plainness are not opposites. A note at high verbosity carries more substance; this checker makes
sure the extra substance is delivered in sentences a busy reader can follow. It measures prose only: tables,
code fences, equations and headings are excluded from the sentence statistics.

Thresholds (prose only):
    mean sentence length      12-22 words
    long sentences            <= 15% of sentences over 30 words
    passive share             <= 15% of sentences
    filler phrases            0
    paragraph length          mean 2-4 sentences, none over 7
    headings                  <= 12 words, and not a bare label (Overview, Details, Summary...)
    first-10-seconds test     the first prose paragraph states the point in <= 120 words

usage:
    python style_check.py <note.md|dir> [--json]
exit 0 only when every file passes.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from pathlib import Path

MEAN_SENT = (14, 22)   # the owner's band: about 15-20 words on average
LONG_SHARE = 0.15
PASSIVE_SHARE = 0.15
MAX_PARAGRAPH_SENTENCES = 7
MAX_HEADING_WORDS = 12

FILLER = [
    "it should be noted", "it is important to note", "it is worth noting", "it is important to understand",
    "in today's fast-paced", "needless to say", "as we all know", "it goes without saying",
    "at the end of the day", "in order to", "due to the fact that", "in the event that",
    "a testament to", "plays a crucial role", "plays a pivotal role", "delve into", "rich tapestry",
    "navigate the complexities", "ever-evolving landscape", "it is imperative", "utilize", "utilise",
    "facilitate", "prior to", "subsequent to", "with regard to", "in terms of", "leverage the",
]
LABEL_HEADINGS = {
    "overview", "introduction", "summary", "details", "background", "conclusion", "notes",
    "key points", "findings", "analysis", "next steps", "appendix", "contents", "context",
}
PASSIVE = re.compile(
    r"\b(?:is|are|was|were|be|been|being|get|got|gets)\b\s+(?:\w+ly\s+)?"
    r"(?:\w+ed|\w+en|shown|made|done|given|taken|held|kept|found|built|sent|written|read|put|set|"
    r"chosen|drawn|known|seen|left|brought|thought)\b", re.IGNORECASE)
ABBREV = ("e.g.", "i.e.", "vs.", "etc.", "cf.", "al.", "fig.", "no.")


def prose_blocks(text: str) -> list[str]:
    """Paragraphs of running prose: no fences, no tables, no headings, no display math."""
    lines = text.splitlines()
    out, buf, in_fence = [], [], False
    for line in lines:
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            if buf:
                out.append(" ".join(buf)); buf = []
            continue
        if in_fence or s.startswith("|") or s.startswith("#") or s.startswith("$$") \
                or s.startswith("> ") or not s:
            if buf:
                out.append(" ".join(buf)); buf = []
            continue
        if s.startswith(("* ", "- ", "1. ", "2. ", "3. ")) and len(s.split()) < 30:
            if buf:
                out.append(" ".join(buf)); buf = []
            continue
        buf.append(s)
    if buf:
        out.append(" ".join(buf))
    return out


def sentences(paragraph: str) -> list[str]:
    sents, cur = [], paragraph
    for a in ABBREV:
        # Only a real abbreviation counts: "et al." yes, the "al." at the end of "material." no.
        cur = re.sub(r"(?<![\w])" + re.escape(a), a.replace(".", "\u2024"), cur)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\u2014\"'(])", cur)
    for p in parts:
        p = p.replace("\u2024", ".").strip()
        if len(p.split()) >= 3:
            sents.append(p)
    return sents


def check(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    body = text
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            body = text[end + 4:]
    paras = [p for p in prose_blocks(body) if len(p.split()) >= 12]
    all_sents = [s for p in paras for s in sentences(p)]
    lens = [len(s.split()) for s in all_sents] or [0]
    mean = statistics.fmean(lens)
    long_share = sum(1 for n in lens if n > 30) / max(len(lens), 1)
    passive = sum(1 for s in all_sents if PASSIVE.search(s)) / max(len(all_sents), 1)
    # The filler rule is a rule about the note's own prose. A word inside a table cell or a verbatim
    # payload is the source's wording, not the author's, and rewriting it would corrupt the record.
    prose_low = " ".join(prose_blocks(body)).lower()
    filler = [f for f in FILLER if f in prose_low]
    para_sents = [len(sentences(p)) for p in paras] or [0]
    headings = [h.strip("# ").strip() for h in re.findall(r"(?m)^#{2,4}\s+(.+)$", body)]
    label_heads = [h for h in headings if h.lower().strip("0123456789. ") in LABEL_HEADINGS]
    long_heads = [h for h in headings if len(h.split()) > MAX_HEADING_WORDS]
    first = paras[0] if paras else ""
    first_words = len(first.split())

    fails = []
    if not (MEAN_SENT[0] <= mean <= MEAN_SENT[1]):
        fails.append(f"mean sentence {mean:.1f} words (target {MEAN_SENT[0]}-{MEAN_SENT[1]})")
    if long_share > LONG_SHARE:
        fails.append(f"{long_share:.0%} of sentences over 30 words (max {LONG_SHARE:.0%})")
    if passive > PASSIVE_SHARE:
        fails.append(f"passive voice in {passive:.0%} of sentences (max {PASSIVE_SHARE:.0%})")
    if filler:
        fails.append("filler or corporate words: " + ", ".join(sorted(set(filler))[:6]))
    if max(para_sents) > MAX_PARAGRAPH_SENTENCES:
        fails.append(f"longest paragraph {max(para_sents)} sentences (max {MAX_PARAGRAPH_SENTENCES})")
    if label_heads:
        fails.append("label headings: " + ", ".join(label_heads[:4]))
    if long_heads:
        fails.append(f"{len(long_heads)} heading(s) over {MAX_HEADING_WORDS} words")
    if first_words > 120:
        fails.append(f"first paragraph {first_words} words (max 120: the point must land in ten seconds)")

    return {
        "note": path.name,
        "sentences": len(all_sents),
        "mean_sentence": round(mean, 1),
        "long_share": round(long_share, 3),
        "passive_share": round(passive, 3),
        "filler": sorted(set(filler)),
        "mean_paragraph_sentences": round(statistics.fmean(para_sents), 1) if para_sents else 0,
        "max_paragraph_sentences": max(para_sents) if para_sents else 0,
        "first_paragraph_words": first_words,
        "fails": fails,
        "ok": not fails,
    }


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
    results, ok = [], True
    for p in targets:
        r = check(p)
        results.append(r)
        ok = ok and r["ok"]
    if as_json:
        print(json.dumps({"ok": ok, "results": results}, indent=2))
        return 0 if ok else 1
    print(f"{'note':56} {'sent':>5} {'mean':>5} {'long':>5} {'pass':>5} {'para':>5} {'first':>5}")
    for r in results:
        print(f"{r['note'][:56]:56} {r['sentences']:5d} {r['mean_sentence']:5.1f} {r['long_share']:5.0%} "
              f"{r['passive_share']:5.0%} {r['max_paragraph_sentences']:5d} {r['first_paragraph_words']:5d}"
              f"  {'ok' if r['ok'] else 'STYLE'}")
    for r in results:
        if not r["ok"]:
            print(f"\n{r['note']}:")
            for f in r["fails"]:
                print("  -", f)
    print(f"\n{sum(1 for r in results if r['ok'])}/{len(results)} notes meet the plain-language bar")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
