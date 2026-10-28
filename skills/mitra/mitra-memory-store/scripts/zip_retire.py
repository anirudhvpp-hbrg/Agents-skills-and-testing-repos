"""Zip retired trees into the Pruning folder with a per-file manifest and sha256 verification.
Copies only: never removes a source file.

usage: py -3.13 zip_retire.py <root> [<root> ...] --name <short-name> [--pruning C:/Users/aniru/Pruning]
                              [--evidence <file-or-dir> ...]
"""
import argparse, csv, hashlib, json, os, shutil, time, zipfile


def sha(src):
    h = hashlib.sha256()
    fh = open(src, "rb") if isinstance(src, str) else src
    with fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roots", nargs="+")
    ap.add_argument("--name", required=True)
    ap.add_argument("--pruning", default=r"C:/Users/aniru/Pruning")
    ap.add_argument("--evidence", nargs="*", default=[])
    a = ap.parse_args()
    out = os.path.join(a.pruning, time.strftime("%Y%m%dT%H%M%S") + "-retire_" + a.name)
    os.makedirs(out)
    summary = {"out": out, "trees": []}
    for root in a.roots:
        base = os.path.basename(root.rstrip("/\\"))
        zpath = os.path.join(out, base + ".zip")
        rows, empty = [], 0
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, allowZip64=True, compresslevel=6) as z:
            for dp, dn, fn in os.walk(root):
                rel_d = os.path.relpath(dp, root).replace("\\", "/")
                if not fn and not dn:
                    z.writestr(rel_d.rstrip("/") + "/", b"")
                    empty += 1
                for f in fn:
                    p = os.path.join(dp, f)
                    rel = os.path.relpath(p, root).replace("\\", "/")
                    rows.append({"rel": rel, "bytes": os.path.getsize(p), "sha256": sha(p)})
                    z.write(p, rel)
        bad = []
        with zipfile.ZipFile(zpath) as z:
            names = set(z.namelist())
            for r in rows:
                if r["rel"] not in names or sha(z.open(r["rel"])) != r["sha256"]:
                    bad.append(r["rel"])
        with open(os.path.join(out, base + ".MANIFEST.csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=["rel", "bytes", "sha256"])
            w.writeheader(); w.writerows(rows)
        t = {"tree": root, "zip": zpath, "files": len(rows), "empty_dirs": empty,
             "source_bytes": sum(r["bytes"] for r in rows), "zip_bytes": os.path.getsize(zpath),
             "zip_sha256": sha(zpath), "verify_failures": len(bad), "failed": bad[:20]}
        summary["trees"].append(t)
        print(json.dumps(t))
    if a.evidence:
        ev = os.path.join(out, "absorption-evidence"); os.makedirs(ev)
        for e in a.evidence:
            (shutil.copytree(e, os.path.join(ev, os.path.basename(e))) if os.path.isdir(e) else shutil.copy2(e, ev))
    json.dump(summary, open(os.path.join(out, "SUMMARY.json"), "w"), indent=1)
    print("DONE", out)


if __name__ == "__main__":
    main()
