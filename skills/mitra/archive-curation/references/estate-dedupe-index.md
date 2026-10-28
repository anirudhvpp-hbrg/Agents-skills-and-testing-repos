# Proving a file exists (or does not) elsewhere in the estate

Use when a folder must be judged keep-or-drop and the deciding question is "is this the only copy?".
Never answer that from folder names or from memory.

## 1. Index the candidate homes, one pass

One `find` per root set, writing `size<TAB>basename<TAB>path`, so matching is a dictionary lookup in
Python rather than N walks:

```bash
cd /c/Users/aniru/Dropbox && find "1. All Important Docs" "0. AP Persistent AI Brain" MITRA \
  -type f -printf '%s\t%f\t%p\n' 2>/dev/null > "C:/Users/aniru/Documents/MitraData/MitraHermesAgent/cache/scratch/shelf-index.tsv"
```

Measured cost on this box (2026-10-23): the curated shelf + brain + MITRA (53,753 files) in about
3 minutes; all of `Dropbox` + `Documents` produced 457,941 Dropbox files before finishing the Dropbox
half and then spent over 20 minutes inside `Documents/<...>/vendor/repos`. So:

- Start with the curated homes. Only widen if they come back with almost nothing.
- A wide scan runs as `terminal(command=..., background=true, notify=true)` with output to a scratch
tsv, and you report per-root progress (`grep -c '^' ` the file, check the tail's root segment)
instead of waiting with the answer held hostage.
- Stop a wide `find` that has answered its question:
  `powershell -NoProfile -Command 'Get-Process find -ErrorAction SilentlyContinue | Stop-Process -Force'`
  (this bash has no `pgrep`).

## 2. Match, then filter

```python
shelf = collections.defaultdict(list)                       # (name, size) -> [paths]
for line in open(idx, encoding='utf-8', errors='replace'):
    size, name, path = line.rstrip('\n').split('\t')
    shelf[(name, int(size))].append(path)
```

Exclude before matching, or you will report a false "already have it":

- git plumbing: `HEAD`, `config`, `description`, `index`, `logs/HEAD`, `info/exclude`,
  `hooks/*.sample` — identical copies exist in every vendored repo;
- vendored copies of the same file inside `third_party/`, `vendor/`, `node_modules/`, `.git/`;
- `*.env.example`, `LICENSE`, `README.md` boilerplate.

## 3. Confirm the pairs that matter

`sha256sum` both sides when the match decides the action (drop vs file). Two files with the same name
and size in the *same* folder are still worth hashing — they may be a real revision pair, and the
difference is history worth keeping.

## 4. Report

One line per claim: files checked, copies found, unique files, and the coverage sentence —
"full pass over Dropbox (457,941 files) and 1. All Important Docs, 0. AP Persistent AI Brain and MITRA
(53,753); Documents partial at 101,642 files when stopped". A user who tests the claim needs those
numbers, not the adjective "unique".
