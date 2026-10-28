"""Assemble a client HTML doc from a sent upGrad style source + a body fragment.

Usage:
  python assemble_upgrad_html.py --style SRC.html --body BODY.html --out OUT.html --title "..."
         [--ban word --ban word ...]
Body uses {{NAVLOGO}} / {{FOOTLOGO}} placeholders. Checks run on the body only.
"""
import argparse, html, pathlib, re, sys

DEFAULT_BAN = ["lesson", "quiz", "student", "flagship", "Copilot in Excel",
               "Copilot in Word", "Copilot in PowerPoint", "TBC"]


def logo(src, cls):
    m = (re.search(r'class="%s"[^>]*src="(data:image[^"]+)"' % cls, src)
         or re.search(r'src="(data:image[^"]+)"[^>]*class="%s"' % cls, src))
    return m.group(1) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", required=True)
    ap.add_argument("--body", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--ban", action="append", default=[])
    a = ap.parse_args()

    src = pathlib.Path(a.style).read_text(encoding="utf-8")
    style = re.search(r"<style>.*?</style>", src, re.S).group(0)
    nav, foot = logo(src, "nav-logo"), logo(src, "footer-logo")
    if not nav or not foot:
        sys.exit("logo data URI not found in style source (nav=%s foot=%s)" % (bool(nav), bool(foot)))

    body = pathlib.Path(a.body).read_text(encoding="utf-8")
    used = {c for grp in re.findall(r'class="([^"]+)"', body) for c in grp.split()}
    missing = sorted(c for c in used if not re.search(r"\." + re.escape(c) + r"\b", style))
    hits = [w for w in DEFAULT_BAN + a.ban if w.lower() in body.lower()]

    body = body.replace("{{NAVLOGO}}", nav).replace("{{FOOTLOGO}}", foot)
    if "{{" in body:
        hits.append("unfilled {{placeholder}}")
    out = ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\"/>\n"
           "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"/>\n"
           "<title>%s</title>\n%s\n</head>\n<body>\n%s\n</body>\n</html>\n"
           % (html.escape(a.title), style, body))
    p = pathlib.Path(a.out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(out, encoding="utf-8")
    print("wrote", p, len(out), "bytes")
    print("classes missing from CSS:", missing or "none")
    print("banned/internal terms in body:", hits or "none")
    sys.exit(1 if missing or hits else 0)


if __name__ == "__main__":
    main()
