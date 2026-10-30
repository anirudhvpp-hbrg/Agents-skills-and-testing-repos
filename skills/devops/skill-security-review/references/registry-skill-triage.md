# Registry skill triage — a marketplace slug, not a repo

For a question like "is there value in installing `clawhub/<a>` … `clawhub/<e>`": there is no repo to clone
and no archive to scan. The registry serves the whole payload in one request, and the body is where the
verdict lives.

## 1. Pull the payload, not the card

`mitra skills inspect clawhub/<slug>` prints a header card only — name, display name, summary, source,
trust, tags. Enough to recognise a slug, never enough to judge one. It also costs ~10–20 s per call, which is
the wrong shape for a batch of ten.

```bash
curl -s "https://clawhub.ai/api/v1/skills/<slug>" -o "<scratch>/<slug>.json"
```

- `/api/v1/skills/<slug>` returns JSON: `skill{slug, displayName, summary, description, author, updatedAt,
  createdAt}`, `latestVersion{version, changelog, license}`, `metadata`, `owner`, `moderation`.
  `skill.description` is the **full SKILL.md including frontmatter** — the actual artefact.
- `/api/skills/<slug>` is a 404 and `/skills/<slug>` is a 307 to the HTML page. Do not conclude the skill is
  missing from those two.
- Write one file per slug into a scratch dir, then read them in a single Python pass. A dozen registry calls
  run in ~40 s sequential at 1–46 KB each; print field summaries, not raw bodies, so a batch stays readable.
- Fetch with `curl` + `json.load`, not through a page-extraction backend: you need the frontmatter exactly
  as served, and extractors mangle it.

## 2. Fields that decide the verdict

| Field | What it settles |
|---|---|
| `skill.description` length | sub-1 KB of body is a prompt template, not a skill |
| `metadata.setup[].key`, `metadata.openclaw.requires.env` | a paid or account-bound SaaS sits behind it (`MESHY_API_KEY`, similar) |
| `metadata.openclaw.requires.bins` | a runtime the estate does not carry (`node`) |
| frontmatter `install:` with `kind: exec` | install-time code: `pip install …`, `npx clawhub install …` |
| frontmatter `platforms:` | not Windows → unusable here however good the body |
| `price:` / `$` in the body, `version: …-commercial` | a sales page shipped as a skill |
| "works with <hub> … API" / a setup-guide URL in line one | a hidden second dependency the skill expects to talk to |
| `metadata.external_endpoints` / a named operator host | the user's content leaves for a third party — decides the review on its own |
| "requires the following other skills" in the body | a dependency chain into one author's private stack |
| `latestVersion.license: null` on a "commercial" bundle | nothing to rely on |
| `moderation.verdict: clean` | a pattern scan (`review.llm_review`), not a review — never quote it as a clean bill |
| `changelog` | the maintainer's own pitch; hype there predicts hype in the body |

Open the body of the shortest and the longest payload in full; skim the rest. A 15 KB body is usually a
philosophy or lifestyle document, and length is not substance.

## 3. Judge against the estate, one line each

For each slug: (a) what mechanism does it add, (b) which installed skill or tool already does that
mechanism, (c) does anything run at install, (d) verdict.

Coverage is a mechanism grep, not a name grep — `grep -ril "<mechanism>" "$HERMES_HOME/skills" --include=SKILL.md`
plus the `references/` layer. A marketplace copy of a mechanism the estate already tunes is a skip even
when it reads better. Cheap existence sweep for a whole batch:

```bash
S="$HOME/Dropbox/0. AP Persistent AI Brain/Skills"   # what HERMES_HOME/skills symlinks to
find "$S" -maxdepth 3 -name SKILL.md | wc -l          # the real skill count, probe it
for n in <name stems>; do find "$S" -maxdepth 3 -iname "*$n*" | head -3; done
```

Skip patterns worth naming out loud:

- a router, "operating system layer", "executes with checkpoints" — the harness already routes skills, and an
  instruction-only router adds a second, unmeasured one.
- a "self-improving / gold standard" framework with pricing badges and a passing-tests claim — the estate has
  a measured loop; sales copy is not a capability.
- a client for one website — add that site's MCP server (one line) instead of a skill.
- a generic lifestyle or productivity text skill — the estate's own version is the tuned one; a marketplace
  copy dilutes it.
- anything whose genuinely new part is a vendor API — the API client is the deliverable, three lines of curl,
  not a skill.

## 4. Other sources in the same request (`official/`, `browse-sh/`)

A batch usually mixes sources, and only `clawhub/` has that JSON route.

- **`official/<category>/<name>`** — Hermes' own optional skills, no registry. Read the body straight from the
  repo:

  ```bash
  curl -s -w "%{http_code}" -o "$out/<name>.md" \
    "https://raw.githubusercontent.com/NousResearch/hermes-agent/main/optional-skills/<category>/<name>/SKILL.md"
  ```

  Treat a non-200 as a wrong path, not a missing skill, and retry once under `optional-skills/<name>/`.
  These are first-party so the security question is settled; the verdict turns on `platforms:` (many are
  `[linux, macos]`), the `dependencies:` list (scipy, matplotlib, SciencePlots, an AGPL upstream tool), and
  whether the estate already computes the same thing. "Official" is trust, not value.
- **`browse-sh/<host>/<slug>`** — no API, but here `mitra skills inspect` *does* print a SKILL.md preview under
  the card, which is enough for a one-line verdict when the entry is small. Its frontmatter carries
  `website:` and a `source:` provenance line; a docs-derived checklist with no scripts is read-and-skip unless
  the user asks for exactly that domain.

## 5. Output shape

Verdict first and at **batch** level ("install none — four are already covered, one is a sales page"), then
one block per slug: what it is, the mechanism, the estate skill that already covers it, the install surface
(`pip install …`, required key). Close with the coverage clause — payloads read, which bodies were read end
to end versus skimmed and why that was enough, which local roots were checked — and the one trigger that
would flip the verdict. A per-slug feature tour with no verdict is the failure this replaces.

Name the one or two that *would* be worth taking at all, with the condition attached, even when the batch
verdict is "install none". A blanket no with no conditional candidate reads as reflexive and gets argued
with; a named "install this one, add that one when <metric> moves" ends the question.
