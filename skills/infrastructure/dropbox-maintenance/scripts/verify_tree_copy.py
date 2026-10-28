#!/usr/bin/env python3
"""Prove a copied tree equals its source before the source is removed.

usage: python verify_tree_copy.py <src> <dst> [--no-hash]
exit:  0 identical (safe to remove src) | 1 mismatch | 2 usage or path error

Compares the relative-path set, every file size and, unless --no-hash, every
sha256. Prints one line per class plus a final VERDICT, so the result can be
quoted in a report without reinterpretation. Reading every file hydrates
online-only placeholders -- that is intended when the owner asked for a local
copy, and is why --no-hash exists for trees that must stay dehydrated.
"""
import hashlib
import os
import sys


def walk(root):
    out = {}
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root)
            try:
                out[rel] = os.path.getsize(full)
            except OSError as exc:
                out[rel] = -abs(exc.errno or 1)
    return out


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    do_hash = "--no-hash" not in argv
    if len(args) != 2:
        print(__doc__)
        return 2
    src, dst = (os.path.abspath(a) for a in args)
    for label, path in (("src", src), ("dst", dst)):
        if not os.path.isdir(path):
            print("%s is not a directory: %s" % (label, path))
            return 2

    source, target = walk(src), walk(dst)
    missing = sorted(k for k in source if k not in target)
    extra = sorted(k for k in target if k not in source)
    size_bad = sorted(k for k in source if k in target and source[k] != target[k])
    print("src files %d  dst files %d" % (len(source), len(target)))
    print("missing %d  extra %d  size mismatch %d" % (len(missing), len(extra), len(size_bad)))
    for label, items in (("missing", missing), ("extra", extra), ("size mismatch", size_bad)):
        if items:
            print("  %s sample: %s" % (label, items[:5]))

    hash_bad = []
    if do_hash:
        for rel in sorted(source):
            if rel in target and source[rel] == target[rel]:
                if sha256(os.path.join(src, rel)) != sha256(os.path.join(dst, rel)):
                    hash_bad.append(rel)
        print("hash mismatch %d" % len(hash_bad))
        if hash_bad:
            print("  hash mismatch sample: %s" % hash_bad[:5])

    failed = bool(missing or extra or size_bad or hash_bad)
    print("VERDICT", "FAIL" if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
