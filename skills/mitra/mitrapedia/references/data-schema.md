# Data schema (v1.1)

One JSON file describes one article. The builder (`scripts/mitrapedia_build.py`) renders it and checks it. Keep it minimal: add a field only when the builder reads it.

Text fields accept these inline marks: `**bold**`, an unabridged-only passage `[[full: sentence text]]` (removed from the normal edition; keep the leading space inside the brackets), a citation `{{s:source-id}}` or `{{s:id1,id2}}`, and a figure reference `{{f:figure-id}}`. HTML is escaped. A line break inside figure labels is `|`.

## Top-level keys (all required, lists may be empty)

| Key | Type | Purpose |
|---|---|---|
| `meta` | object | Article metadata (below) |
| `infobox` | list | `[{section, rows:[[label, value], ...]}]` |
| `glossary` | object | `{ "ACR": "meaning" }`; an acronym is accepted if it is here or defined inline as "(ACR)" |
| `sources` | list | Evidence register |
| `versions` | list | Versions of the main artifact |
| `timeline` | list | Dated events |
| `claims` | list | Material claims with evidence |
| `decisions` | list | Decisions made and decisions pending |
| `discrepancies` | list | The discrepancy register |
| `uncertainties` | list | Known gaps |
| `revisions` | list | Article revision history |
| `checks` | list | Arithmetic assertions |
| `figures` | list | Figure definitions |
| `sections` | list | Article structure and blocks |

## meta

`title`, `subtitle`, `subject_type`, `version` (string, for example "1.1"), `last_updated` (ISO date), `last_updated_text` (US date text), `release_class` (one of Draft reconstruction, Evidence-incomplete, Internally reviewed, Source-verified, Authoritative), `filename` (plain subject name ending `.html`; no edition, version, final or date), `status_banner`, `distribution_note`, `lead` (list of paragraph strings). Optional: `lead_figure` (figure id shown after the lead), `categories` (list of strings), `distribution_note_normal` (the note shown in the normal edition; defaults to `distribution_note`). `filename` is the **normal** edition's name; the unabridged name is derived as `<stem> - Unabridged.html`.

## sources

`id`, `description`, `type`, `date` (ISO or "undated"), `authority`, `completeness`, `independence`, `relevance`, `validity`, `access` (`read`, `extract`, `partial` or `not_read`). Citation numbers follow order of first use in the text.

## versions

`name`, `date`, `size`, `md5` (optional), `on_disk` (true or false), `note`, `current` (true on exactly one entry, and it must carry the latest date). A version that is not on disk needs a discrepancy that names it.

## timeline

`iso`, `date_text`, `text`, `sources` (ids), optional `full_only` (true hides the event from the normal edition's table). Must be in date order and not later than `meta.last_updated`.

## claims

`id`, `text`, `kind` (`observed`, `stated`, `computed`, `inferred`, `unknown`), `sources` (ids), `status` (`supported`, `open`, `withdrawn`). Rules:
- `observed`, `stated`, `computed` need at least one source.
- `stated` also needs `by` (role) and `on` (ISO date) and a cited source dated `on`.
- `inferred` needs `basis`.
- A cited source must have `access` of `read`, `extract` or `partial`.

## decisions

`kind`: `made` or `pending`. All need `decision`, `by`, `rationale` (write "not recorded" when the evidence does not say), `status`.
- `made` also needs `when` and `sources` (or an explicit "not recorded" rationale).
- `pending` also needs `position`.

## discrepancies

`id`, `issue`, `evidence`, `evidence_ids`, `severity` (critical, high, medium, low), `disposition` (open, resolved, withdrawn), `action`, `blocks_publication` (true or false). An open item with `blocks_publication: true` stops the build.

## uncertainties

`id`, `item`, `impact`, `probe`, `decisive` (true or false). Decisive gaps forbid the Source-verified and Authoritative classes.

## revisions

`version`, `date`, `summary`, `evidence`. The last entry must equal `meta.version` and `meta.last_updated`.

## checks

`{ name, parts:[numbers], total }`. The builder fails if the parts do not sum to the total. Use for any number the article states that is a sum.

## figures

`id`, `kind`, `caption`, `alt` (text description; required), optional `note`, `legend` (`[{color,label}]`), and `data` per kind. Colors are names (`gray blue orange purple green red light amber mid pale`) or hex.

| kind | `data` |
|---|---|
| `timeline` | `events:[{date, label, color, level}]`; level `u1` or `u2` (above axis) or `d1` or `d2` (below) |
| `stacked_bar` | `unit`, `grid`, `rows:[{label, total, segments:[{value,color,name}]}]` (segments must sum to total) |
| `bars` | `unit`, `items:[{label, value, color}]` |
| `range_bars` | `items:[{label, low, high, color, approx?}]` |
| `paired_bars` | `unit`, `colors:[a,b]`, `groups:[{label, sub, a:{value,note}, b:{value,note}}]` |
| `gantt` | `unit`, `items:[{label, low, high, color}]` |
| `flow` | `source?`, `sink?`, `lanes:[{label, nodes:[{text, fill}]}]` (node text uses `|` for line breaks) |
| `heat_table` | `corner`, `cols`, `rows`, `cells:{"row,col":"own"/"not"}`, `labels?` |
| `ladder` | `items:[{label, sub, color}]` |
| `chips` | `legend:[{status,label,color}]`, `items:[{text,status}]`, `expect_counts?` |
| `donut` | `from_chips: figure-id` or `parts:[{label,value,color}]`; `center`, `center_sub` |

## sections

`[{id, title, level (2 or 3), audit (optional boolean), blocks:[...]}]`. Headings are rendered in order and feed the contents box. `full_only: true` on any block hides it from the normal edition. `audit: true` marks a section as part of the audit record (unabridged edition only; the whole section is omitted from the normal edition) (sources, versions, claims, discrepancies, gaps, revision history; put anything that cites or points at the register, claims or gaps here, never in a normal section): source-method wording such as "transcript", "mailbox", "search" or "not found" is allowed there and is rejected everywhere else (see `writing-doctrine.md`). Block types:

| type | fields |
|---|---|
| `p` | `text` |
| `ul` | `items` |
| `callout` | `text`, `tone` (`info`, `warn` or empty) |
| `table` | `caption`, `headers`, `rows` (a total row is `{"cells":[...]}`); optional `sum_col`, `sum_expect` to check the column sum |
| `figure` | `id` |
| `pair` | `blocks` (two blocks side by side) |
| `timeline_table`, `decisions` (`filter`: made or pending), `claims`, `discrepancies`, `uncertainties`, `versions`, `revisions`, `glossary`, `sources` | generated from the top-level lists |

Choose sections to fit the subject. Nothing requires the PwC section set.

## What the builder will not do

It does not check that a source truly supports a claim, that a rationale is adequate, or that an article is readable to a newcomer. Those are review steps (see SKILL.md section 8).
