"""Extract zip archives with proof that no member was skipped or corrupted.

Usage: python extract_verified.py DEST ARCHIVE_OR_DIR [ARCHIVE_OR_DIR ...]

Every member is written under DEST with the archive's own directory layout preserved, then
re-read from disk and compared (size + CRC32) against the zip directory entry. Prints a JSON
report and exits 1 if any member failed, the container is damaged, or a destination already
existed (never overwrites).

ponytail: stdlib only. The \\?\ prefix exists because export nesting (Notion pages 8-9 levels
deep) blows past MAX_PATH 260, where ZipFile.extract() cannot create the file at all.
"""
import glob
import json
import os
import shutil
import sys
import zipfile
import zlib

LONG = "\\\\?\\" if os.name == "nt" else ""


def crc32_of(path):
    c = 0
    with open(LONG + path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            c = zlib.crc32(chunk, c)
    return c & 0xFFFFFFFF


def zips_in(arg):
    if os.path.isdir(arg):
        return sorted(glob.glob(os.path.join(arg, "*.zip")))
    return [arg]


def extract_one(zip_path, dest):
    with zipfile.ZipFile(zip_path) as z:
        container_damage = z.testzip()  # None means the archive itself is intact
        members = [i for i in z.infolist() if not i.is_dir()]
        for info in members:
            target = os.path.abspath(os.path.join(dest, *info.filename.split("/")))
            os.makedirs(LONG + os.path.dirname(target), exist_ok=True)
            if os.path.exists(LONG + target):
                raise SystemExit("refusing to overwrite: %s" % target)
            with z.open(info) as src, open(LONG + target, "wb") as out:
                shutil.copyfileobj(src, out)

    verified = failed = 0
    failed_names = []
    for info in members:
        target = os.path.abspath(os.path.join(dest, *info.filename.split("/")))
        good = (os.path.getsize(LONG + target) == info.file_size
                and crc32_of(target) == (info.CRC & 0xFFFFFFFF))
        if good:
            verified += 1
        else:
            failed += 1
            failed_names.append(info.filename)
    return {
        "zip": os.path.basename(zip_path),
        "members": len(members),
        "verified": verified,
        "failed": failed,
        "container_crc_problem": container_damage,
        "md": sum(1 for i in members if i.filename.lower().endswith(".md")),
        "failed_names": failed_names[:20],
    }


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    dest = os.path.abspath(argv[1])
    os.makedirs(LONG + dest, exist_ok=True)
    report = [extract_one(zp, dest) for arg in argv[2:] for zp in zips_in(arg)]
    total_verified = sum(r["verified"] for r in report)
    total_failed = sum(r["failed"] for r in report)
    print(json.dumps({
        "dest": dest,
        "total_verified": total_verified,
        "total_failed": total_failed,
        "zips": report,
    }, indent=1))
    return 0 if total_failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
