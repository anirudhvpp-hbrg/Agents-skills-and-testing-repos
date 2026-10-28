# Decode an omp / host session HTML export into readable Markdown.
#
#   python decode_omp_session.py <file-or-dir> [--out DIR] [--summary]
#
# The transcript is a base64 JSON blob inside a <script> tag; the visible HTML is UI chrome. Decoding the JSON and
# rendering entries[] is the only way to get the conversation, the tool calls and the provider errors out.

from __future__ import annotations

import argparse
import base64
import collections
import json
import os
import re
import sys
from pathlib import Path

SCRIPT_RE = re.compile(r"<script[^>]*>(.*?)</script>", re.S)
B64_RE = re.compile(r"^[A-Za-z0-9+/=\s]+$")


def decode(path: Path) -> dict | None:
    """The largest base64 <script> block that parses as JSON, largest first."""
    html = path.read_text(encoding="utf-8", errors="replace")
    for block in sorted(SCRIPT_RE.findall(html), key=len, reverse=True):
        s = block.strip()
        if len(s) < 1000 or not B64_RE.match(s[:300]):
            continue
        try:
            return json.loads(base64.b64decode(s))
        except Exception:
            continue
    return None


def _blocks(message: dict) -> list[dict]:
    c = message.get("content")
    if isinstance(c, str):
        return [{"type": "text", "text": c}]
    return c or []


def render(doc: dict) -> str:
    h = doc.get("header") or {}
    out = [f"# {h.get('title')}", f"session {h.get('id')} · {h.get('timestamp')} · cwd {h.get('cwd')}", ""]
    for e in doc.get("entries") or []:
        t, ts = e.get("type"), e.get("timestamp")
        if t == "message":
            m = e.get("message") or {}
            for b in _blocks(m):
                bt = b.get("type")
                if bt == "text" and (b.get("text") or "").strip():
                    out.append(f"## {m.get('role')} · {ts}\n{b['text'].strip()}\n")
                elif bt == "thinking" and (b.get("thinking") or "").strip():
                    out.append(f"> thinking · {ts}: {b['thinking'].strip()[:900]}\n")
                elif bt in ("tool_use", "tool_call"):
                    call = b.get("input") or b.get("arguments")
                    out.append(f"### tool {b.get('name')} · {ts}\n```\n{json.dumps(call, ensure_ascii=False)[:1500]}\n```\n")
                elif bt == "tool_result":
                    c = b.get("content")
                    if isinstance(c, list):
                        c = " ".join(x.get("text", "") for x in c if isinstance(x, dict))
                    out.append(f"### result · {ts}\n```\n{str(c)[:1200]}\n```\n")
        elif t == "custom":
            ct, d = e.get("customType"), (e.get("data") or {})
            if ct == "tool_execution_start":
                out.append(f"### TOOL {d.get('toolName') or d.get('name')} · {ts}\n```\n{json.dumps(d, ensure_ascii=False)[:1200]}\n```\n")
            elif ct == "memory_recall":
                out.append(f"### memory_recall · {ts}\n{str(d.get('text'))[:3000]}\n")
        elif t == "custom_message":
            out.append(f"### reminder [{e.get('customType')}] · {ts}\n{str(e.get('content'))[:800]}\n")
        elif t == "model_usage" and e.get("stopReason") == "error":
            out.append(f"### MODEL ERROR {e.get('model')} ({e.get('purpose')}) · {ts}\n{str(e.get('errorMessage'))[:300]}\n")
        elif t == "model_change":
            out.append(f"### model → {e.get('model')} · {ts}\n")
    return "\n".join(out)


def summarise(path: Path, doc: dict) -> str:
    h = doc.get("header") or {}
    entries = doc.get("entries") or []
    users = [b.get("text", "") for e in entries if e.get("type") == "message"
             and (e.get("message") or {}).get("role") == "user" for b in _blocks(e["message"])
             if b.get("type") == "text" and (b.get("text") or "").strip()]
    tools = collections.Counter(e["data"].get("toolName") for e in entries
                                if e.get("type") == "custom" and e.get("customType") == "tool_execution_start")
    errors = collections.Counter((e.get("model"), e.get("purpose")) for e in entries
                                 if e.get("type") == "model_usage" and e.get("stopReason") == "error")
    models = [e.get("model") for e in entries if e.get("type") == "model_change"]
    lines = [f"{path.name}", f"  title      : {h.get('title')}", f"  started    : {h.get('timestamp')}",
             f"  entries    : {len(entries)}", f"  user turns : {len(users)}",
             f"  models     : {models or '-'}", f"  tools      : {dict(tools.most_common(8))}",
             f"  errors     : {dict(errors) or 0}"]
    if users:
        lines.append("  asks:")
        lines += ["    - " + " ".join(u.split())[:220] for u in users]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Decode omp session HTML exports to Markdown")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out", default=".")
    ap.add_argument("--summary", action="store_true", help="print the summary only, write nothing")
    args = ap.parse_args()

    files: list[Path] = []
    for p in map(Path, args.paths):
        files += sorted(p.glob("*.html")) if p.is_dir() else [p]
    if not files:
        print("no .html exports found", file=sys.stderr)
        return 1

    out_dir = Path(args.out)
    failed = 0
    for f in files:
        doc = decode(f)
        if not doc or "entries" not in doc:
            print(f"{f.name}: no decodable base64 JSON — not an omp export, or the blob moved", file=sys.stderr)
            failed += 1
            continue
        print(summarise(f, doc))
        if not args.summary:
            out_dir.mkdir(parents=True, exist_ok=True)
            dest = out_dir / (f.stem + ".md")
            dest.write_text(render(doc), encoding="utf-8")
            print(f"  -> {dest} ({dest.stat().st_size} bytes)")
        print()
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
