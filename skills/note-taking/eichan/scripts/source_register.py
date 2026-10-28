#!/usr/bin/env python3
"""Source register — the identity of every source, sealed so that only MITRA can read it.

A note may say that it used a source. What it must never do is spell out which source. It carries a sealed
reference instead, in this form:

    {{P:S7K2M9Q4}}          short sealed code: standing letter, then a keyed code
    {{P:gAAAAAB...}}        inline sealed payload: standing letter, then a Fernet ciphertext

Both resolve only with the key in the local vault. To a reader of the note they are opaque; to MITRA, and to
Anirudh inside his own Mitra system, they open into the file name, the path, the version and what the source
supported. The register holds the plaintext record; the key decrypts.

usage:
    python source_register.py init    <note_id> [--title "..."]
    python source_register.py add     <note_id> --ref <path|url> [--standing P|S|U|I]
                                                [--what "..."] [--sensitive "..."] [--name "..."]
    python source_register.py token   <note_id> <SRC-id> [--inline] [--no-standing]
    python source_register.py tokens  <note_id>                  # token -> entry, for pasting
    python source_register.py list    <note_id> [--json]
    python source_register.py resolve <note_id> [SRC-id ...]     # the plaintext answer, for Anirudh
    python source_register.py reveal  <note_id> <note.md>        # what a note's references point at
    python source_register.py scan    <note_id> <note.md> [--json]   # gate: identity leaks + bad references
    python source_register.py selftest

    optional: --vault <dir>   default $MITRA_VAULT_SOURCES or C:\\MITRA\\vault\\sources

Refuses to run without the cryptography package rather than falling back to home-made crypto.

Exit codes: 0 ok; 1 a gate failed or a lookup failed; 2 usage error.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import sys
from datetime import datetime
from pathlib import Path

try:
    from cryptography.fernet import Fernet, InvalidToken
except ImportError:  # pragma: no cover
    sys.exit("ERROR: the cryptography package is required (present in the live runtimes). "
             "Not falling back to hand-rolled crypto.")

KB_DEFAULT = Path("C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/0.  AP Knowledge Base")
VAULT_DEFAULT = Path(os.environ.get("MITRA_VAULT_SOURCES") or (KB_DEFAULT / "Support Folders" / "registers"))
KEY_DEFAULT = Path(os.environ.get("MITRA_KEY_SOURCES") or "C:/MITRA/vault/keys/sources.key")
STANDING = {"P": "first-hand artefact from a party involved",
            "S": "published outside material",
            "U": "informal or unverifiable channel",
            "I": "this note's own inference"}

TOKEN_RE = re.compile(r"\{\{([PSUI]):([A-Za-z0-9_\-=]+)\}\}")

LEAK_PATTERNS = [
    (r"\b[A-Za-z]:[/\\]", "absolute path"),
    (r"(?<![\w])/(?:Users|home)/[\w.-]+", "absolute path"),
    (r"\\\\[A-Za-z0-9._-]+\\", "UNC path"),
    (r"\bhttps?://\S+", "URL"),
    (r"\bwww\.\S+", "URL"),
    (r"\b[\w.+-]+@[\w-]+\.[\w.]{2,}\b", "email address"),
    (r"\b(?:Dropbox|OneDrive|Google Drive)\b", "storage service name"),
    (r"\b\w+\.(?:pptx?|docx?|xlsx?|pdf|mp4|mov|mkv|wav|mp3|m4a|zip|7z|csv|jsonl|json)\b",
     "file name with extension"),
    (r"\b[0-9a-f]{32,}\b", "content hash"),
    (r"(?<![\w.])@[A-Za-z0-9_]{2,}", "handle"),
]


# ---------------------------------------------------------------- vault, key

def vault_dir(args) -> Path:
    d = Path(args.vault) if getattr(args, "vault", None) else VAULT_DEFAULT
    d.mkdir(parents=True, exist_ok=True)
    return d


def path_for(note_id: str, args) -> Path:
    safe = re.sub(r"[^A-Za-z0-9._-]+", "-", note_id).strip("-")
    return vault_dir(args) / f"{safe}.sources.json"


def key_bytes(args, create: bool = True) -> bytes:
    p = Path(getattr(args, "key", None) or KEY_DEFAULT)
    if p.exists():
        return base64.urlsafe_b64decode(p.read_text(encoding="ascii").strip())
    if not create:
        sys.exit(f"ERROR: no key at {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    raw = secrets.token_bytes(32)
    p.write_text(base64.urlsafe_b64encode(raw).decode("ascii"), encoding="ascii")
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass
    print(f"key created: {p}", file=sys.stderr)
    return raw


def fernet(args):
    return Fernet(base64.urlsafe_b64encode(key_bytes(args)))


def short_code(note_id: str, src_id: str, args) -> str:
    mac = hmac.new(key_bytes(args), f"{note_id}|{src_id}".encode(), hashlib.sha256).digest()
    return base64.b32encode(mac).decode("ascii")[:8]


def seal(note_id: str, entry: dict, args, inline: bool, with_standing: bool = True) -> str:
    prefix = entry["standing"] if with_standing else ""
    if inline:
        payload = fernet(args).encrypt(f"{note_id}|{entry['id']}".encode()).decode("ascii")
    else:
        payload = short_code(note_id, entry["id"], args)
    return f"{{{{{prefix}:{payload}}}}}"


def open_token(token_standing: str, payload: str, note_id: str, reg: dict, args) -> dict | None:
    """Resolve a sealed payload to a register entry, or None."""
    if len(payload) == 8 and re.fullmatch(r"[A-Z2-7]{8}", payload):
        for e in reg["sources"]:
            if hmac.compare_digest(short_code(note_id, e["id"], args), payload):
                return e
        return None
    try:
        plain = fernet(args).decrypt(payload.encode("ascii")).decode()
    except (InvalidToken, ValueError):
        return None
    nid, _, sid = plain.partition("|")
    if nid != note_id:
        return None
    return next((e for e in reg["sources"] if e["id"] == sid), None)


# ---------------------------------------------------------------- register i/o

def load(note_id: str, args) -> dict:
    p = path_for(note_id, args)
    if not p.exists():
        sys.exit(f"ERROR: no register for {note_id!r} at {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def save(reg: dict, args) -> Path:
    p = path_for(reg["note_id"], args)
    p.write_text(json.dumps(reg, indent=2, ensure_ascii=False), encoding="utf-8")
    return p


def sha_file(p: Path, cap: int = 256 * 1024 * 1024):
    if not p.is_file() or p.stat().st_size > cap:
        return None
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------- commands

def cmd_init(args):
    p = path_for(args.note_id, args)
    if p.exists():
        sys.exit(f"ERROR: register already exists at {p} (refusing to overwrite)")
    key_bytes(args)                                  # create the key up front
    reg = {"note_id": args.note_id, "title": args.title or "",
           "created": datetime.now().isoformat(timespec="seconds"), "sources": []}
    save(reg, args)
    print(json.dumps({"ok": True, "register": str(p)}, indent=2))


def cmd_add(args):
    reg = load(args.note_id, args)
    ref = args.ref
    kind = "url" if re.match(r"^(https?|ftp)://", ref, re.I) else "file"
    name = args.name or (Path(ref).name if kind == "file" else ref)
    entry = {"id": f"SRC-{len(reg['sources']) + 1}", "kind": kind, "ref": ref, "name": name,
             "sha256": sha_file(Path(ref)) if kind == "file" else None,
             "standing": (args.standing or "P").upper(), "what": args.what or "",
             "sensitive": args.sensitive or "", "added": datetime.now().isoformat(timespec="seconds")}
    if entry["standing"] not in STANDING:
        sys.exit(f"ERROR: standing must be one of {sorted(STANDING)}")
    if kind == "file" and not Path(ref).exists():
        print(f"WARNING: {ref} does not exist; recorded anyway", file=sys.stderr)
    reg["sources"].append(entry)
    save(reg, args)
    print(json.dumps({"ok": True, "added": entry, "token": seal(reg["note_id"], entry, args, args.inline),
                      "total": len(reg["sources"])}, indent=2))


def cmd_token(args):
    reg = load(args.note_id, args)
    entry = next((e for e in reg["sources"] if e["id"] == args.src_id), None)
    if not entry:
        sys.exit(f"ERROR: no {args.src_id} in {args.note_id}")
    print(seal(reg["note_id"], entry, args, args.inline, with_standing=not args.no_standing))
    return 0


def cmd_tokens(args):
    reg = load(args.note_id, args)
    for e in reg["sources"]:
        print(f"{seal(reg['note_id'], e, args, args.inline):24} {e['id']:7} [{e['standing']}] {e['name']}")
    return 0


def cmd_list(args):
    reg = load(args.note_id, args)
    counts = {}
    for s in reg["sources"]:
        counts[s["standing"]] = counts.get(s["standing"], 0) + 1
    if args.json:
        print(json.dumps({"register": reg["note_id"], "counts": counts, "sources": reg["sources"]}, indent=2))
        return 0
    print(f"{reg['note_id']}   {len(reg['sources'])} sources   {counts}")
    for s in reg["sources"]:
        print(f"  {s['id']:7} [{s['standing']}] {seal(reg['note_id'], s, args, False)}  {s['name']}")
        print(f"          ref: {s['ref']}")
        if s["what"]:
            print(f"          what: {s['what']}")
        if s["sensitive"]:
            print(f"          sensitive: {s['sensitive']}")
    return 0


def cmd_resolve(args):
    reg = load(args.note_id, args)
    want = set(args.ids or [])
    picked = [s for s in reg["sources"] if not want or s["id"] in want]
    if want and len(picked) != len(want):
        print(f"ERROR: unknown ids {sorted(want - {s['id'] for s in picked})}", file=sys.stderr)
        return 1
    for s in picked:
        print(f"{s['id']}  [{s['standing']}]  {s['ref']}")
        if s["what"]:
            print(f"        used for: {s['what']}")
        if s["sensitive"]:
            print(f"        sensitive because: {s['sensitive']}")
    return 0


def cmd_reveal(args):
    reg = load(args.note_id, args)
    text = Path(args.note).read_text(encoding="utf-8", errors="replace")
    found = TOKEN_RE.findall(text)
    if not found:
        print("no sealed references in this note")
        return 0
    print(f"{len(found)} sealed reference(s) in {Path(args.note).name}:")
    seen = set()
    for standing, payload in found:
        if payload in seen:
            continue
        seen.add(payload)
        entry = open_token(standing, payload, reg["note_id"], reg, args)
        if entry is None:
            print(f"  {{{{{standing}:{payload}}}}}  UNRESOLVED — not in this register or key mismatch")
            continue
        print(f"  {{{{{standing}:{payload}}}}}  {entry['id']} [{entry['standing']}] {entry['name']}")
        print(f"      {entry['ref']}")
        if entry["what"]:
            print(f"      used for: {entry['what']}")
    return 0


def identity_strings(reg: dict) -> list[tuple[str, str]]:
    out = []
    for s in reg["sources"]:
        out.append((s["id"], s["ref"]))
        out.append((s["id"], s["name"]))
        stem = Path(s["name"]).stem
        if len(stem) >= 6:
            out.append((s["id"], stem))
        for tok in re.split(r"[^A-Za-z0-9]+", stem):
            if len(tok) >= 5 and not tok.isdigit():
                out.append((s["id"], tok))
        if s.get("sha256"):
            out.append((s["id"], s["sha256"]))
        # `sensitive` is prose explaining why a source is sensitive ("file name and path", "participant names"),
        # not an identity string. Word-matching it flagged every ordinary use of "path" or "name" in a note and
        # buried the real findings, so it is not scanned. Identity is the ref, the name, its tokens and the hash.
    seen, uniq = set(), []
    for sid, text in out:
        if text and text.lower() not in seen:
            seen.add(text.lower())
            uniq.append((sid, text))
    return uniq


def cmd_scan(args):
    reg = load(args.note_id, args)
    p = Path(args.note)
    raw = p.read_text(encoding="utf-8", errors="replace")
    tokens = TOKEN_RE.findall(raw)
    stripped = TOKEN_RE.sub(" ", raw)                 # sealed references are not leaks; their plaintext would be

    findings = []
    for pat, label in LEAK_PATTERNS:
        for m in re.finditer(pat, stripped, re.IGNORECASE):
            findings.append({"kind": label, "match": m.group(0)[:80],
                             "line": stripped.count("\n", 0, m.start()) + 1})
    for sid, ident in identity_strings(reg):
        if len(ident) < 4:
            continue
        for m in re.finditer(re.escape(ident), stripped, re.IGNORECASE):
            findings.append({"kind": f"register identity ({sid})", "match": ident[:80],
                             "line": stripped.count("\n", 0, m.start()) + 1})
    unresolved = []
    for standing, payload in tokens:
        if open_token(standing, payload, reg["note_id"], reg, args) is None:
            unresolved.append(f"{{{{{standing}:{payload}}}}}")
    ok = not findings and not unresolved

    if args.json:
        print(json.dumps({"ok": ok, "note": str(p), "register": reg["note_id"],
                          "sealed_references": len(tokens), "findings": findings,
                          "unresolved": unresolved}, indent=2))
    else:
        print(f"SHARE CHECK: {p.name}  against register {reg['note_id']}")
        print(f"  sealed references: {len(tokens)}"
              f"{' (all resolve)' if tokens and not unresolved else ''}")
        if ok:
            print("  CLEAN — no source identity, path, URL, handle or hash in the note")
        if finds := findings:
            print(f"  {len(finds)} LEAK(S):")
            for f in finds:
                print(f"    line {f['line']:>4}  {f['kind']}: {f['match']}")
        if unresolved:
            print(f"  {len(unresolved)} UNRESOLVED reference(s): {unresolved[:5]}")
    return 0 if ok else 1


def cmd_selftest(args):
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="srctest-"))
    class A:  # stand-in for the parsed args
        vault = str(tmp / "registers"); note_id = "selftest-note"
        key = str(tmp / "keys" / "sources.key")
    a = A()
    reg = {"note_id": a.note_id, "title": "t", "created": "x", "sources": []}
    e = {"id": "SRC-1", "kind": "file", "ref": "C:/x/SECRET-NAME.pptx", "name": "SECRET-NAME.pptx",
         "sha256": None, "standing": "P", "what": "numbers", "sensitive": "", "added": "x"}
    reg["sources"].append(e); save(reg, a)
    token = seal(reg["note_id"], e, a, False)
    checks = []
    checks.append(("token shape", bool(TOKEN_REG_SEARCH(token))))
    checks.append(("short code round trip", open_token("P", token[4:-2], reg["note_id"], reg, a) == e))
    inline = seal(reg["note_id"], e, a, True)
    payload = inline[4:-2]
    checks.append(("inline round trip", open_token("P", payload, reg["note_id"], reg, a) == e))
    tampered = payload[:-4] + ("AAAA" if payload[-4:] != "AAAA" else "BBBB")
    checks.append(("tamper rejected", open_token("P", tampered, reg["note_id"], reg, a) is None))
    checks.append(("wrong note rejected", open_token("P", payload, "other-note", reg, a) is None))
    for name, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    return 0 if all(ok for _, ok in checks) else 1


TOKEN_REG_SEARCH = re.compile(r"\{\{[PSUI]:[A-Za-z0-9_\-=]+\}\}").search


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--vault")
    ap.add_argument("--key")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init"); p.add_argument("note_id"); p.add_argument("--title"); p.set_defaults(fn=cmd_init)
    p = sub.add_parser("add"); p.add_argument("note_id"); p.add_argument("--ref", required=True)
    p.add_argument("--name"); p.add_argument("--standing"); p.add_argument("--what")
    p.add_argument("--sensitive"); p.add_argument("--inline", action="store_true"); p.set_defaults(fn=cmd_add)
    p = sub.add_parser("token"); p.add_argument("note_id"); p.add_argument("src_id")
    p.add_argument("--inline", action="store_true"); p.add_argument("--no-standing", action="store_true")
    p.set_defaults(fn=cmd_token)
    p = sub.add_parser("tokens"); p.add_argument("note_id"); p.add_argument("--inline", action="store_true")
    p.set_defaults(fn=cmd_tokens)
    p = sub.add_parser("list"); p.add_argument("note_id"); p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_list)
    p = sub.add_parser("resolve"); p.add_argument("note_id"); p.add_argument("ids", nargs="*")
    p.set_defaults(fn=cmd_resolve)
    p = sub.add_parser("reveal"); p.add_argument("note_id"); p.add_argument("note"); p.set_defaults(fn=cmd_reveal)
    p = sub.add_parser("scan"); p.add_argument("note_id"); p.add_argument("note")
    p.add_argument("--json", action="store_true"); p.set_defaults(fn=cmd_scan)
    p = sub.add_parser("selftest"); p.set_defaults(fn=cmd_selftest)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
