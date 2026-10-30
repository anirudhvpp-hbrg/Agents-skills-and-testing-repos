# Surveying a whole marketplace or registry

For "go through <catalogue site> and tell me everything worth adding". The site is usually a view over a
git repo of components; survey the repo, not the HTML. The output is a short install-or-skip list plus an
honest account of how much was actually read.

## Procedure

1. **Find the shape from the CLI, then enumerate the tree.** A vendor CLI's help text names the component
   categories it can install (`--skill`, `--agent`, `--command`, `--hook`, `--mcp`, `--setting`, `--mod`).
   The package often ships no components — they are fetched from raw.githubusercontent at install time, so
   read the source for the catalogue base path rather than assuming the tarball has it. Then:

   ```bash
   curl -s "https://api.github.com/repos/<owner>/<repo>/git/trees/main?recursive=1" -o tree.json
   ```

   Parse with `json.loads(text, strict=False)` — tree JSON carries filenames with control characters and a
   strict parse dies on them. Count blobs per category before promising coverage; a directory listing on
   the website will not tell you whether there are 90 skills or 900.

2. **Pull every body in one fetch, not N requests.** A blobless sparse clone gets the whole components
   tree in one operation and keeps the bodies greppable offline:

   ```bash
   git clone --depth 1 --filter=blob:none --no-checkout <url> repo
   cd repo && git sparse-checkout init --cone && git sparse-checkout set <components/dir>
   git checkout main
   ```

   900+ skill directories came down at about 90 MB. Per-file `raw.githubusercontent` requests for the same
   set is the wrong shape: slower, rate-limited, and not searchable afterwards.

3. **Measure the catalogue before sampling it.** Two numbers separate a real catalogue from a generated
   one, and neither is visible in a single install:

   - **median body word count** and **how many bodies are under 100 words**. A 1,044-word median with 8
     stubs means the bulk is authored prose; a low median means the whole catalogue is scaffolding and the
     shortlist is empty no matter how good the names read.
   - **how many items carry any `.py`/`.sh`/`.js`/`.ts` file**. That count decides whether SkillSpector is
     worth running at all: when 78% of items are markdown-only, run the grep substitute (see the parent
     skill) and save the scanner for the minority with an executable surface.

4. **Overlap-check against the estate before shortlisting.** Build the set of installed skill directory
   names from `find <skills root> -name SKILL.md`, then mark each catalogue slug that already exists.
   Vendored copies ship under decorated names — `docx-official`, `xlsx-official`, `pptx-official`,
   `pdf-official` are the same Anthropic skills as the installed `docx`, `xlsx`, `pptx`, `pdf`, and a
   catalogue can carry the same skill twice under both names. Report the duplicate count, because it sets
   the real size of the decision.

5. **Read in tiers and publish the tiers.** A shortlist is built on descriptions, not bodies, and the
   answer must say so:

   | tier | what it means |
   |---|---|
   | frontmatter + description | name and description read for every item — cheap, and what the shortlist rests on |
   | mechanical full scan | every body and supporting file read by script for exec/credential/host patterns |
   | partial body | first quarter or more read by eye |
   | full body | whole file read by eye |

   Give counts and percentages per tier, as a table, unprompted. "Read 916 skills" when 7 bodies were read
   is the failure this table exists to prevent; the percentage on the body row will be small and that is
   the honest answer. Where an item is on the shortlist, read enough of it to defend the recommendation —
   a shortlist built on descriptions alone should be labelled as such.

6. **One category per pass.** Survey and report skills, then agents, then commands, hooks, mods, plugins —
   each with its own verdict. A single smeared pass over every category hides which category produced the
   recommendation and makes the counts unauditable.

7. **Split install from borrow-the-idea.** Anything whose runtime is not this harness is a pattern to read,
   not a package to add: Claude Code JSON hook configs, TypeScript function-hook "mods", marketplace.json
   plugin bundles. Name the three or four whose *idea* is worth copying (dangerous-command blocking, env-file
   protection, force-push blocking, secret scanning) rather than installing them.

8. **If you do install, adapt rather than drop in.** Copy the directory, then rewrite the frontmatter (`name`,
   a trigger-led `description`, `platforms:` audited against what the body actually invokes, and a provenance
   block recording `source`, the true upstream path and a **quoted** adaptation date — an unquoted YAML date
   crashes the loader, see `hermes-agent-skill-authoring`). Insert an adaptation block directly under the H1
   naming which upstream instruction is overridden and what local tool replaces it; keep the upstream body
   verbatim below that block. Correct any documented CLI that disagrees with the script's real argument parser,
   copy payload dirs unchanged, then load each skill back with `skill_view` and recount the tree.

## Stub families are detected by shape, not by reading

A generated family fails as a set. Group catalogue skills by `(word-count bucket, file count)` and grep the
bodies and scripts for a generic placeholder marker (`# Main logic here`, `self.results['findings'] = []`,
`TODO: implement`). Nine skills shared a 495-501 word count, exactly three scripts each, and one placeholder;
all nine printed "Completed successfully! Findings: 0". One grep found the family. Reading items one at a time
never surfaces it, because each stub is individually plausible — which is why the parent skill's
run-the-script check and this shape check are both needed.

## Pitfalls

- **A description is a claim, not evidence of substance.** Long, specific descriptions appear above stub
  bodies; only the run-and-parse checks in the parent skill separate them. When a sample has already failed
  those checks, say so before the catalogue numbers, or the reader weighs the catalogue by the same prose.
- **Site counts and repo counts drift.** Enumerate the repo, then spot-check that the site renders the same
  names; quote the repo numbers.
- **Category names are not domain relevance.** `scientific` (139) and web-framework `development` (230) can
  be the two largest categories and still contain nothing for this user. Pick categories by what the work is,
  and say which large categories were excluded and why, so the reader knows the shortlist is a filter and not
  the whole.
- **A gap is a finding.** A catalogue can have zero coverage of a domain the user works in — no geometry, no
  mesh, no 3D skill in 916 items. Report the absence and stop; promoting the nearest tangential item to fill
  the silence is how a review hands back something worse than an empty answer.
- **File count is not code volume.** Check total bytes against file count before calling something a codebase:
  one entry carried 328 python files in 0.2 MB, dominated by 56-line benchmark answer dumps in `results/`.
- **Duplicated content under different slugs.** Deduplicate before counting (`docx` / `docx-official`,
  `skill-creator` three times) and check the estate for the same skill already installed.
