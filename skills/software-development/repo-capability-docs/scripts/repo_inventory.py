#!/usr/bin/env python3
"""repo_inventory.py - first pass over a Git repository before documenting it.

    python repo_inventory.py <repo> [--json <out.json>] [--max-files N]

Answers, without reading source semantics: what is in the tree, what language it is,
where it starts, how it is tested, what it declares as configuration, and what is
secret-shaped (listed by name, never opened). Everything it prints is OBSERVED from
the filesystem or from `git`; nothing is inferred.

Stdlib only. Exits 0 on success, 2 on a bad path.
"""
import argparse
import json
import os
import re
import subprocess
import sys

SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "venv", ".venv", "env", "__pycache__",
    "dist", "build", ".next", ".nuxt", "target", "vendor", "third_party", "site-packages",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox", ".eggs", ".cache",
    "coverage", ".idea", ".vscode", "egg-info",
}

LANG = {
    ".py": "Python", ".pyi": "Python", ".ts": "TypeScript", ".tsx": "TypeScript",
    ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin", ".scala": "Scala",
    ".rb": "Ruby", ".php": "PHP", ".cs": "C#", ".fs": "F#", ".c": "C", ".h": "C/C++ header",
    ".cpp": "C++", ".cc": "C++", ".hpp": "C++ header", ".m": "Objective-C", ".swift": "Swift",
    ".sh": "Shell", ".bash": "Shell", ".ps1": "PowerShell", ".psm1": "PowerShell",
    ".sql": "SQL", ".md": "Markdown", ".rst": "reStructuredText", ".txt": "Text",
    ".html": "HTML", ".css": "CSS", ".scss": "SCSS", ".vue": "Vue", ".svelte": "Svelte",
    ".yaml": "YAML", ".yml": "YAML", ".toml": "TOML", ".json": "JSON", ".ini": "INI",
    ".cfg": "INI", ".dockerfile": "Dockerfile", ".proto": "Protobuf", ".lua": "Lua",
    ".ex": "Elixir", ".exs": "Elixir", ".dart": "Dart", ".r": "R", ".jl": "Julia",
}

SECRET_NAME = re.compile(
    r"(^\.env$|^\.env\.|\.pem$|\.key$|\.p12$|\.pfx$|^id_rsa|^id_ed25519|credential|secret|token)",
    re.I,
)
TEST_NAME = re.compile(r"(^test_.*\.py$|.*_test\.py$|.*\.(test|spec)\.(js|ts|tsx|jsx)$)")
CONFIG_EXT = {".toml", ".yaml", ".yml", ".ini", ".cfg", ".json"}


def run(cmd, cwd):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=60)
        return p.stdout.strip() if p.returncode == 0 else None
    except Exception:
        return None


def git_info(root):
    info = {}
    for key, cmd in {
        "head": ["git", "rev-parse", "HEAD"],
        "short": ["git", "rev-parse", "--short", "HEAD"],
        "branch": ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        "remote": ["git", "config", "--get", "remote.origin.url"],
        "last_commit": ["git", "log", "-1", "--format=%cI %s"],
        "tracked": ["git", "ls-files"],
        "tags": ["git", "tag", "--points-at", "HEAD"],
    }.items():
        out = run(cmd, root)
        if key == "tracked":
            info["tracked_files"] = len(out.splitlines()) if out else 0
        else:
            info[key] = out
    status = run(["git", "status", "--porcelain"], root)
    info["dirty_files"] = len(status.splitlines()) if status else 0
    return info


def walk(root, max_files):
    files, skipped, total = [], {}, 0
    for dirpath, dirnames, filenames in os.walk(root):
        keep = []
        for d in dirnames:
            if d in SKIP_DIRS or d.endswith(".egg-info"):
                skipped[d] = skipped.get(d, 0) + 1
            else:
                keep.append(d)
        dirnames[:] = keep
        for f in filenames:
            total += 1
            if total > max_files:
                return files, skipped, total, True
            full = os.path.join(dirpath, f)
            files.append(os.path.relpath(full, root).replace("\\", "/"))
    return files, skipped, total, False


def count_lines(path):
    try:
        with open(path, "rb") as fh:
            return sum(1 for _ in fh)
    except Exception:
        return 0


def entry_points(root, files):
    eps = []
    if "pyproject.toml" in files:
        text = open(os.path.join(root, "pyproject.toml"), encoding="utf-8", errors="ignore").read()
        m = re.search(r"\[project\.scripts\](.*?)(\n\[|\Z)", text, re.S)
        if m:
            for line in m.group(1).splitlines():
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    eps.append(f"pyproject [project.scripts] {line}")
        for grp, body in re.findall(r'\[project\.entry-points\."([^"]+)"\](.*?)(?=\n\[|\Z)', text, re.S):
            for line in body.splitlines():
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    eps.append(f"entry point group {grp}: {line}")
        mp = re.search(r"\[tool\.poetry\.scripts\](.*?)(\n\[|\Z)", text, re.S)
        if mp:
            for line in mp.group(1).splitlines():
                if "=" in line and line.strip() and not line.strip().startswith("#"):
                    eps.append(f"pyproject [tool.poetry.scripts] {line.strip()}")
        if re.search(r"\[project\.gui-scripts\]", text):
            eps.append("pyproject [project.gui-scripts] declared")
    if "package.json" in files:
        try:
            pj = json.load(open(os.path.join(root, "package.json"), encoding="utf-8"))
        except Exception:
            pj = {}
        for k in ("main", "module", "bin"):
            if k in pj:
                eps.append(f"package.json {k}: {json.dumps(pj[k])[:120]}")
        for name in (pj.get("scripts") or {}):
            eps.append(f"package.json scripts.{name}")
    for f in files:
        if f.endswith("__main__.py"):
            eps.append(f"module entry {f}")
    for f in files:
        if f in ("Dockerfile", "docker-compose.yml", "Makefile", "justfile") or f.startswith("docker/"):
            eps.append(f"build/run file {f}")
    for f in files:
        if f.startswith(".github/workflows/") and f.endswith((".yml", ".yaml")):
            eps.append(f"CI workflow {f}")
    for f in files:
        if re.match(r"^(bin|scripts)/[^/]+$", f):
            eps.append(f"script {f}")
    return eps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--json")
    ap.add_argument("--max-files", type=int, default=60000)
    a = ap.parse_args()
    root = os.path.abspath(a.repo)
    if not os.path.isdir(root):
        print(f"not a directory: {root}", file=sys.stderr)
        return 2

    files, skipped, total, truncated = walk(root, a.max_files)
    lang, loc, modules, tests, configs, secrets, docs = {}, {}, [], [], [], [], []
    sizes = []
    deepest = ("", 0)
    for rel in files:
        ext = os.path.splitext(rel)[1].lower()
        name = os.path.basename(rel)
        full = os.path.join(root, rel)
        try:
            size = os.path.getsize(full)
        except OSError:
            size = 0
        sizes.append((size, rel))
        if rel.count("/") > deepest[1]:
            deepest = (rel, rel.count("/"))
        if SECRET_NAME.search(name):
            secrets.append(rel)          # name only, never opened
        if TEST_NAME.search(name) or rel.startswith(("tests/", "test/")):
            tests.append(rel)
        if ext in CONFIG_EXT and rel.count("/") <= 1:
            configs.append(rel)
        if name.lower().startswith(("readme", "install", "changelog", "contributing", "license", "copying")):
            docs.append(rel)
        if ext in LANG:
            lang[LANG[ext]] = lang.get(LANG[ext], 0) + 1
            if ext not in {".md", ".json", ".yaml", ".yml", ".toml", ".txt"}:
                modules.append(rel)
                loc[LANG[ext]] = loc.get(LANG[ext], 0) + count_lines(full)

    top = {}
    for rel in files:
        head = rel.split("/")[0] if "/" in rel else "(root files)"
        top[head] = top.get(head, 0) + 1

    inv = {
        "repo": root,
        "git": git_info(root),
        "file_census": {
            "files_walked": len(files),
            "raw_entries_seen": total,
            "truncated": truncated,
            "skipped_dirs": skipped,
            "by_top_level": dict(sorted(top.items(), key=lambda kv: -kv[1])),
        },
        "languages": dict(sorted(lang.items(), key=lambda kv: -kv[1])),
        "lines_of_code_by_language": dict(sorted(loc.items(), key=lambda kv: -kv[1])),
        "source_modules": modules,
        "tests": tests,
        "config_files": configs,
        "secret_shaped_files_not_opened": secrets,
        "docs_present": docs,
        "entry_points": entry_points(root, files),
        "largest_files": [{"bytes": s, "path": p} for s, p in sorted(sizes, reverse=True)[:10]],
        "deepest_path": {"path": deepest[0], "depth": deepest[1]},
    }

    if a.json:
        json.dump(inv, open(a.json, "w", encoding="utf-8"), indent=2)
        print(f"json: {a.json}")

    g = inv["git"]
    print(f"REPO      {root}")
    print(f"GIT       {g.get('branch')} @ {g.get('short')}  dirty={g.get('dirty_files')}  tracked={g.get('tracked_files')}")
    print(f"REMOTE    {g.get('remote')}")
    print(f"LAST      {g.get('last_commit')}")
    fc = inv["file_census"]
    print(f"FILES     {fc['files_walked']} walked (skipped {sum(fc['skipped_dirs'].values())} dirs: "
          f"{', '.join(list(fc['skipped_dirs'])[:6])}){' TRUNCATED' if truncated else ''}")
    print(f"LANGUAGES {', '.join(f'{k}:{v}' for k, v in inv['languages'].items())}")
    print(f"LOC       {', '.join(f'{k}:{v}' for k, v in loc.items())}")
    print(f"MODULES   {len(modules)}   TESTS {len(tests)}   CONFIGS {len(configs)}   DOCS {len(docs)}")
    print(f"SECRETS   {len(secrets)} name-matched, not opened")
    print("ENTRY POINTS")
    for e in inv["entry_points"]:
        print(f"  - {e}")
    print("TOP LEVEL")
    for k, v in list(fc["by_top_level"].items())[:12]:
        print(f"  {v:6d}  {k}")
    print(f"DEEPEST   {deepest[0]} (depth {deepest[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
