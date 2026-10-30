# Sorting Notion / workspace exports

Every Notion `ExportBlock-*.zip` has the same anatomy, and it is what makes the classification cheap: one container folder `Private & Shared/`, then one *block folder* per export, then one *container page* per folder (a `.md` named `<Folder> <32-hex>.md` sitting beside the folder it belongs to), then the notes. Some blocks are pure time buckets, some are pure topic buckets, and a big workspace export holds a mix.

## Anatomy

```
Private & Shared/
├── 2026 Meeting Notes 31abd898cf6e8035bdb5ec7683752710.md   <- container page (belongs to the folder)
├── 2026 Meeting Notes/            <- block folder, flat pile of dated notes
├── Export Pages/                  <- block folder of topic folders
│   ├── Export Pages 3a8bd...md    <- container page for the block
│   ├── Articles/  Articles 30ebd...csv   <- topic folder + its own index page
│   └── Mindset/   Mindset 371bd...md
└── Export Pages 2/                <- a second export of the same topics (overlap expected)
```

Depth reaches 9–10 levels in a real workspace. Windows MAX_PATH (260) breaks `zipfile.extract` and plain `open()` on those paths, so extract and walk with the `\\?\` prefix (`open("\\\\?\\" + path,"wb")`, `os.makedirs("\\\\?\\" + dir)`); `zipfile.ZipFile.extract()` alone fails mid-way with `FileNotFoundError` and leaves a partial tree. That prefix takes backslashes only — build every extracted path with `os.sep` before prefixing, or the whole run dies with `WinError 123: The filename, directory name, or volume label syntax is incorrect` on every member, which looks like a bad filename and is a separator.

Same-file duplicates are normal: `name.md` and `name.md` in a sibling topic folder, or the same note exported into two blocks. Group by SHA-256 and report the groups; never delete.

## Routing table

| What it is | Where it goes |
|---|---|
| Time-bucket block (`Mar-26`, `2026 Meeting Notes`, `Old meeting Notes`, `Personal Meetings`) | one time shelf: `<shelf>/<YYYY-MM>/` |
| Nested collection inside a time block (`Meeting Notes All/`, `Move these notes/SR Meeting Notes/`, `May Meeting Notes (1)/`) | same time shelf — the collection name is not a second dimension |
| Block folder that is a topic (`Export Pages/Articles`, `Read Later`, `Prompt Library`) | topic shelf; merge the same topic from every block into one sub-shelf |
| Topic folder's own index page (`Articles 30ebd...csv`, `Mindset 371bd...md`) | beside its topic shelf, never in review |
| Block container page (`<Block> <32-hex>.md` at `Private & Shared/` root) | `_Block Index` of the matching shelf |
| Collection container page (stem equals a sibling folder and carries no date) | `_Block Index` |
| Client/programme folder (`Alphabets/<Client>/`, `<Client> <id>.md` beside it) | `<Client>` folder; the container page goes inside that folder |
| `Temp Files/`, `Rough Workbook/`, `Untitled`, `XXXXXX —` | review shelf, with the reason |

## Date rules (meeting notes)

1. Filename prefix `^YYMMDD[ _-–—]` — note the em dash variant; without it a whole class of notes reads as undated.
2. If the prefix lands in the future, the title is a typo: use the body's `**Date:** DD Month YYYY` line instead (a note titled `280408-` whose body says 08 April 2026 belongs in 2026-04).
3. No prefix: scan the first ~2 KB of the body for `DD Month YYYY`, `YYYY-MM-DD`, `DD/MM/YYYY`.
4. Still nothing: the file is an attachment or a genuinely undated note. An attachment (`.png`, `.csv`, `.pdf`) follows its nearest dated ancestor folder; a note goes to `<shelf>/_Undated`.

## Verify

Aim to reconcile `files in zips == rows planned == files on disk after`, then re-check each extracted file against its zip entry on size and CRC32 (`zlib.crc32` over the bytes vs `ZipInfo.CRC`) — the container's own `testzip()` passing does not prove your extraction wrote every file. Report empty folders and duplicate groups as their own numbers.

Verify folders as well as files: a Notion export carries no explicit directory entries, so build the implied directory set from every member path and check each one exists on disk — a member whose parent directory was skipped shows up as a missing folder, not a missing file, and a file-only check passes while the tree is wrong.

Loose exports dropped beside the archives arrive with export noise in the name (`<title>.md-<8hex>.txt`). Strip the hash first and the `.md` second (`re.sub(r"-[0-9a-f]{6,10}$", "", stem)` then `re.sub(r"\.md$", "", stem)`); in the other order the hash is no longer at the end and the result keeps a `.md` stranded inside the filename.
