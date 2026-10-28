#!/usr/bin/env python3
"""Static pre-delivery audit for a surgically revised single-file HTML document.

Hard invariants (fail the run): identical CSS, identical embedded data: assets,
balanced tags, resolving in-page anchors, and absence of stale terms you name.
Structural counts are reported as deltas rather than pass/fail, because a
legitimate surgical edit adds a table row or a note.

    python html_diff_audit.py source.html revised.html
    python html_diff_audit.py source.html revised.html V2 "8 Oct" "12 Oct" "re-present"

Exit 0 = every hard invariant held. Exit 1 = at least one broke.
"""
import re
import sys
from html.parser import HTMLParser

VOID = {"br", "img", "meta", "link", "hr", "input", "source", "area",
        "base", "col", "embed", "param", "track", "wbr"}


class Balance(HTMLParser):
    """Track tag nesting; report mismatches instead of raising."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack:
            self.errors.append("extra </%s>" % tag)
            return
        if self.stack[-1] == tag:
            self.stack.pop()
            return
        self.errors.append("</%s> while <%s> open" % (tag, self.stack[-1]))
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i] == tag:
                del self.stack[i:]
                return


def style_blocks(s):
    return re.findall(r"<style[^>]*>(.*?)</style>", s, re.S)


def assets(s):
    return re.findall(r'(?:src|href)="(data:[^"]+)"', s)


def count(s, pat):
    return len(re.findall(pat, s))


def visible_text(s):
    body = s[s.index("<body"):] if "<body" in s else s
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", body, flags=re.S)
    body = re.sub(r'data:[^"]+', " ", body)
    return " ".join(re.sub(r"<[^>]+>", " ", body).split())


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    src_path, rev_path, terms = argv[1], argv[2], argv[3:]
    src = open(src_path, encoding="utf-8").read()
    rev = open(rev_path, encoding="utf-8").read()

    hard = []
    sa, sb = style_blocks(src), style_blocks(rev)
    hard.append(("CSS <style> blocks identical", sa == sb, "%d block(s)" % len(sa)))
    ia, ib = assets(src), assets(rev)
    hard.append(("embedded data: assets identical", ia == ib, "%d asset(s)" % len(ia)))

    parser = Balance()
    parser.feed(rev)
    detail = "; ".join(parser.errors[:3])
    if not detail and parser.stack:
        detail = "unclosed: %s" % parser.stack[:5]
    hard.append(("tags balanced", not parser.errors and not parser.stack, detail or "clean"))

    ids = set(re.findall(r'id="([^"]+)"', rev))
    missing = sorted({h for h in re.findall(r'href="#([^"]+)"', rev) if h not in ids})
    hard.append(("in-page anchors resolve", not missing, str(missing[:5])))

    if terms:
        text = visible_text(rev)
        hits = {t: text.count(t) for t in terms if text.count(t)}
        hard.append(("stale terms absent", not hits, str(hits) if hits else "none found"))

    width = max(len(name) for name, _, _ in hard)
    for name, passed, detail in hard:
        print("%-4s %-*s %s" % ("PASS" if passed else "FAIL", width, name, detail))

    print("\nstructural deltas (informational, not pass/fail):")
    for label, pat in (("sections", r"<section\b"), ("tables", r"<table\b"),
                       ("rows", r"<tr\b"), ("headings h1-h3", r"<h[123]\b"),
                       ("note blocks", r'class="note"')):
        a, b = count(src, pat), count(rev, pat)
        print("  %-14s %3d -> %3d  (%+d)" % (label, a, b, b - a))

    passed = sum(1 for _, ok, _ in hard if ok)
    print("\n%d/%d hard checks passed | %d -> %d chars (%+.1f%%)"
          % (passed, len(hard), len(src), len(rev),
             100.0 * (len(rev) - len(src)) / max(len(src), 1)))
    return 0 if passed == len(hard) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
