---
name: skill-creator
description: "Use when installing, creating or consolidating workspace skills."
version: 1.1.0
author: Mitra Hermes
license: Complete terms in LICENSE.txt
metadata:
  hermes:
    tags: [skills, authoring, installation, consolidation]
    related_skills: [hermes-agent-skill-authoring]
---

# Skill Creator

## When to Use
- Installing a skill from a URL, zip, local file or archive into the workspace `skills/` tree.
- Authoring a new skill from scratch, or updating or restructuring an existing one.
- Turning a finished artefact (prompt, spec, PDF, repo, transcript) into a reusable competency — delegate to the CCRE agent described below.
- Consolidating skills that restate the same class of task into one umbrella: procedure and file-surgery pitfalls in `references/maintaining-skills.md`.

Prefer folding a duplicate into an existing umbrella over writing a new sibling. A library of near-identical skills routes badly (the router picks the thinner one) and the copies drift apart. `references/maintaining-skills.md` carries the merge procedure, the CRLF/backslash editing traps, and the retirement step.

## Compiling a skill from an existing artifact: use the CCRE agent

If the request is to turn an existing artifact (a prompt, spec, PDF, repo, transcript, workflow, rubric or demo) into
a reusable competency ("compile this into a skill", "extract the capability", "ccre compile ..."), spawn the CCRE
agent instead of writing the skill by hand. Use delegate_task with the whole card
`Dropbox/MITRA/40 MITRA/40 Agents/ccre/AGENT.md` as context, plus the artifact paths, the target use case and the
memory_search hits. CCRE writes a tested package to `Downloads/Mitra Artifacts/<date> CCRE - <id>/` and never installs
it. Install it with skill_manage only after Anirudh approves. Use this skill directly when the procedure is already
known and only needs writing down.

This skill provides guidance for creating effective skills using the existing tool system.

## About Skills

Skills are modular, self-contained packages that extend the agent's capabilities by providing specialized knowledge, workflows, and tools. They transform a general-purpose agent into a specialized agent equipped with procedural knowledge.

### What Skills Provide

1. **Specialized workflows** - Multi-step procedures for specific domains
2. **Tool integrations** - Instructions for working with specific file formats or APIs
3. **Domain expertise** - Company-specific knowledge, schemas, business logic
4. **Bundled resources** - Scripts, references, and assets for complex tasks

### Core Principle

**Concise is Key**: Only add context the agent doesn't already have. Challenge each piece of information: "Does this justify its token cost?" Prefer concise examples over verbose explanations.

## Skill Structure

Every skill consists of a required SKILL.md file and optional bundled resources:

```
skill-name/
├── SKILL.md (required)
│   ├── YAML frontmatter metadata (required)
│   │   ├── name: (required)
│   │   └── description: (required)
│   └── Markdown instructions (required)
└── Bundled Resources (optional)
    ├── scripts/          - Executable code (Python/Bash/etc.)
    ├── references/       - Documentation intended to be loaded into context as needed
    └── assets/           - Files used in output (templates, icons, fonts, etc.)
```

### SKILL.md Components

**Frontmatter (YAML)** - Required fields:

- **name**: Skill name in hyphen-case (e.g., `weather-api`, `pdf-editor`)
- **description**: **CRITICAL** - Primary triggering mechanism
  - Must state what the skill does and the words that should trigger it, inside 60 characters
  - Specific trigger scenarios belong in the body's `## When to Use` — they cannot fit in a 60-char field
  - Example: `description: PDF page rotation, merge, split and text extraction.`

**Body (Markdown)** - Loaded after skill triggers:

- Detailed usage instructions
- How to call scripts and read references
- Examples and best practices
- Use imperative/infinitive form ("Use X to do Y")

### Bundled Resources

**scripts/** - When to include:
- Code is repeatedly rewritten
- Deterministic execution needed (avoid LLM randomness)
- Examples: PDF rotation, image processing
- Must test scripts before including

**references/** - When to include:
- **ONLY** when documentation is too large for SKILL.md (>500 lines)
- Database schemas, complex API specs that agent needs to reference
- Agent reads these files into context as needed
- **NOT for**: API reference docs, usage examples, tutorials (put in SKILL.md instead)
- **Rule of thumb**: If it fits in SKILL.md, don't create a separate reference file

**assets/** - When to include:
- Files used in output (not loaded to context)
- Templates, icons, boilerplate code
- Copied or modified in final output

**Important**: Most skills don't need all three. Choose based on actual needs.

### What NOT to Include

Do NOT create auxiliary documentation files:
- README.md - Instructions belong in SKILL.md
- INSTALLATION_GUIDE.md - Setup info belongs in SKILL.md
- CHANGELOG.md - Not needed for local skills
- API_REFERENCE.md - Put API docs directly in SKILL.md
- USAGE_EXAMPLES.md - Put examples directly in SKILL.md
- Any other documentation files - Everything goes in SKILL.md unless it's too large

**Critical Rule**: Only create files that the agent will actually execute (scripts) or that are too large for SKILL.md (references). Documentation, examples, and guides ALL belong in SKILL.md.

## Installing a Skill

Install target: `<skills-root>/<category>/<skill-name>/`. In this estate the live root is
`C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/Skills`, reached by the harness through a
symlink, so a copy lands in one tree and appears everywhere. Create a category directory for a
new subject area (`cloud/`, `security/`) rather than dumping into the root.

Installing one skill is step 5 below; installing a batch out of a downloaded repo sweep starts at
step 0. Batch triage, the adopt/conditional/redundant/skip decision table and the extraction
commands are in `references/harvesting-external-skills.md`.

### Step 0 — Measure the baseline first

Before adding anything, record what the tree looks like now, or you cannot report what the install
did:

```sh
reach lint "<skills-root>"
reach overlap "<skills-root>" --top 40
```

Keep both outputs. Step 7 compares against them. Procedure and thresholds: skill `skill-reach`.

### Step 1 — Obtain content

| Source | Action |
|---|---|
| URL (single file) | Fetch content via curl or web_fetch |
| URL (zip/archive) | Download and extract to a staging directory |
| Local file (SKILL.md) | Read directly |
| Local archive (zip) | Extract to a staging directory |

Stage under the scratch dir, never inside the skills root — a half-copied tree in Dropbox is a sync
storm.

### Step 2 — Identify what is actually a skill

1. Locate SKILL.md files (may be at top level, in `skills/<name>/`, or under a plugin path).
2. Inventory the batch before reading any of it in full:
   `python -c "import zipfile;z=zipfile.ZipFile(p);print([n for n in z.namelist() if n.lower().endswith('skill.md')])"`
   For a folder of unknowns, triage at README / first-two-pages depth — see the reference file.
3. Classify every item, and reconcile the counts so nothing silently drops
   (adopt / conditional / already-covered / skip / content-not-capability).

### Step 3 — Select few, not all

Take the items whose mechanism fills a named gap in the estate. A vendor repo of 179 skills is not
179 installs: harvest the handful that carry a method you lack. Wholesale activation of an upstream
skill family imports their trigger collisions, their platform assumptions and their maintenance debt
in one move.

**A folder of documents is not a skill set either.** Papers, white papers and decks become *references*
inside a skill that already exists, or a citation register — never one skill per document. Build a skill
only when the corpus yields a method you will actually execute ("decide whether this should be an agent,
and with which topology"), and put the rest in a register carrying claim, number, date and a stale-after
date so a decade-old market figure is not quoted in a current deck. A 25-file corpus usually supports two
or three skills at most; if the plan is one skill per file, the plan is wrong.

**A batch that mixes skills with notes, audits or reports is two jobs.** Skills get installed; notes get
filed at their canonical home, and only the mechanism inside them is absorbed — after every factual claim
in them is re-probed against live state, because audit notes describe the day they ran, not today.
`references/harvesting-external-skills.md` §2f carries the check order.

### Step 4 — Check the package is self-contained

Grep the selected directory for `../` links and for references to sibling folders (`agents/`,
`docs/`). A skill copied alone with a link to `../../docs/codex.md` ships a dead pointer. Either
the directory already carries its own `agents/`, `docs/`, `references/`, `scripts/` (copy it whole),
or rewrite the link to a local path.

### Step 4b — Prove the skill actually runs

A skill that carries a checker, a script or a renderer is verified only by producing one real output
with it. Before calling the install finished:

1. Produce a genuine artefact through the skill's own procedure — not the bundled template, which
   proves only that the template parses.
2. Run the skill's self-check on that artefact and quote the result (`OK <path>`, exit code).
3. Where the output is visual, render it and look at it before reporting. A passing check and a
   correct-looking figure are two different claims.
4. Resolve the interpreter from the estate's recorded selection rather than hardcoding a path, then
   put that resolution into the skill body so the next session inherits it.

Report the check output and what you looked at. "The skill is installed" without a passing artefact
is the same class of claim as "the tests pass" without a run.

### Step 5 — Install the directory

1. Copy the **entire skill directory** (SKILL.md and all sibling files) to
   `<skills-root>/<category>/<name>/`.
2. **The directory name must equal the frontmatter `name`.** Underscored upstream directories with
   hyphenated frontmatter names fail lint with `name-mismatch`; rename the directory, do not edit
   the name.
3. If an install/setup file exists (e.g. INSTALL.md), follow it — the result must still land in the
   target path above.

### Step 6 — Cut the description to the index budget

An imported skill usually arrives with a 200–1000 char description. The index truncates past ~57
chars, so an untrimmed import is invisible to routing before anything else can go wrong.

1. Replace it with a trigger-first one-liner inside 60 characters.
2. Keep the upstream text in the body, right after the H1, as
   `_Upstream description: <full text>_` — traceability without a second frontmatter field.
3. Rewrite programmatically across a batch (regex the `description:` block up to the next top-level
   key), then assert every new value is under 60 chars before writing.
   **A folded `description: >` (or `|`) block defeats that regex**: it swallows the keys that follow it
   (`activation:`, `tags:`, `canonical_source:`) into the captured text and deletes them from the
   frontmatter. Check the result of every rewrite — a blank line where the description ended and the
   upstream text carrying `tags:` is the tell — then restate that frontmatter block explicitly, moving
   the dropped keys into `metadata.hermes`.
4. Avoid `all`, `any`, `everything` in a description — the linter flags an unbounded attractor and
   the skill attracts requests that are not its job.

### Step 7 — Measure again and report the delta

```sh
reach lint "<skills-root>"
reach overlap "<skills-root>" --all
```

State the numbers: skills before/after, lint errors before/after, worst new overlap. A new skill
above ~0.45 against a neighbour gets retuned or it is not finished. Report what was measured, never
"the skills now route correctly".

**Rewording can raise overlap, so re-measure after every rewrite.** Overlap is lexical, and shared
function words carry more weight than the distinguishing noun: `"Manage X on Agent Platform"` and
`"Publish Y in the Agent Platform registry"` moved from 0.46 to 0.56 because both kept *manage/publish*
plus the product name. Separate them by changing the **noun**, not the verb — `catalogue` vs
`prompt templates` dropped the same pair to 0.20. Budget two passes: trim, measure, retune, measure again.

**Watch for a warning that only appears after trimming.** The linter flags `all`, `any`, `everything`
as an unbounded attractor, so `"until all findings are resolved"` passes step 6 and fails step 7 —
rewrite as `"until findings are resolved"` rather than ignoring the warning.

## Pitfalls when installing

- **Never `uv pip install` a skill's CLI into a shared runtime venv.** Tool installs pull their own
  pydantic/rich and silently move a version the harness pins. Give the tool its own venv built from
  a signed base interpreter, then shim it onto PATH (`~/bin/<tool>`). After any install into a shared
  venv, run `uv pip check --python <that python>` and treat a pin violation as a break you caused.
- **`empty-skill-directory` info lines are expected.** A `category/skill/SKILL.md` tree reports every
  category folder as empty; that is the layout, not a defect.
- **Long descriptions break routing before lint can see the problem.** Trim in step 6, not after the
  overlap report confuses you.
- **A copied skill is not yet a verified skill.** Resolve it with `skills_list` / `skill_view` after
  install; the harness reads a different path than the one you wrote to, and only the load proves it
  is in the index. A skill that ships its own check script is not verified until you have produced
  one real artefact through it and the check passed on that artefact (see step 4b).
- **`mitra skills list` truncates the name column at about 19 characters.** A three-skill install then
  greps as two, because the long name printed as `training-quality-anal…`. Grep a leading fragment
  (`grep -i training`), never the full name, and confirm each one with `skill_view(name)` — the load is
  the proof, the list is only the index.
- **"Already covered" is decided by mechanism, not by name.** Before minting a skill, grep the live
  tree for the machinery the candidate wraps (the binary, the library, the format) — an estate umbrella
  often already carries it in a `references/` file while its one-line description never says the word.
  Name-checking alone re-installs capabilities that exist.
- **A copied skill's cross-references point at the source collection, not at this estate.** After the
  copy, grep the new directory for `related_skills:`, "bundled `<name>` skill" and `../`: a pointer to a
  sibling you did not install, or to the source's own persona family, ships a dead end. Rewrite each to
  the live equivalent (the estate umbrella plus the reference file that covers it) or to the docs URL.
  Do the estate rewrites in the same pass — `hermes <cmd>` to the estate's `mitra <cmd>`, and
  `~/.hermes` / `%LOCALAPPDATA%\hermes` to `$HERMES_HOME`, confirmed with `mitra config path` rather
  than assumed.
- **A pointer is not an internalization.** If the body's operative instruction is "read the clone",
  the capability was never installed. Carry the procedure and its working files into the skill
  directory — `references/harvesting-external-skills.md` §2b.
- **A description containing `:` must be quoted.** `description: Use for X: do Y` is parsed as a YAML
  mapping and aborts the call with `mapping values are not allowed here`.
- **A skill_manage batch is atomic.** One rejected op rolls back every op in the call. Re-issue the
  whole batch after fixing the cause, and keep `delete` as the sole op in its own call.

## Skill Creation Process (from scratch)

1. **Understand** - Clarify use cases with concrete examples
2. **Plan** - Identify needed scripts, references, assets
3. **Initialize** - Run init_skill.py to create template
4. **Edit** - Implement SKILL.md and resources
5. **Validate** (optional) - Run quick_validate.py to check format
6. **Iterate** - Improve based on real usage

## Skill Naming

- Use lowercase letters, digits, and hyphens only; normalize user-provided titles to hyphen-case (e.g., "Plan Mode" -> `plan-mode`).
- When generating names, generate a name under 64 characters (letters, digits, hyphens).
- Prefer short, verb-led phrases that describe the action.
- Namespace by tool when it improves clarity or triggering (e.g., `gh-address-comments`, `linear-address-issue`).
- Name the skill folder exactly after the skill name.

## Step-by-Step Guide

### Step 1: Understanding the Skill with Concrete Examples

Skip this step only when the skill's usage patterns are already clearly understood. It remains valuable even when working with an existing skill.

To create an effective skill, clearly understand concrete examples of how the skill will be used. This understanding can come from either direct user examples or generated examples that are validated with user feedback.

For example, when building an image-editor skill, relevant questions include:

- "What functionality should the image-editor skill support? Editing, rotating, anything else?"
- "Can you give some examples of how this skill would be used?"
- "I can imagine users asking for things like 'Remove the red-eye from this image' or 'Rotate this image'. Are there other ways you imagine this skill being used?"
- "What would a user say that should trigger this skill?"

To avoid overwhelming users, avoid asking too many questions in a single message. Start with the most important questions and follow up as needed for better effectiveness.

Conclude this step when there is a clear sense of the functionality the skill should support.

### Step 2: Planning the Reusable Skill Contents

To turn concrete examples into an effective skill, analyze each example by:

1. Considering how to execute on the example from scratch
2. Identifying what scripts, references, and assets would be helpful when executing these workflows repeatedly

**Planning Checklist**:
- ✅ **Always needed**: SKILL.md with clear description and usage instructions
- ✅ **scripts/**: Only if code needs to be executed (not just shown as examples)
- ❌ **references/**: Rarely needed - only if documentation is >500 lines and can't fit in SKILL.md
- ✅ **assets/**: Only if files are used in output (templates, boilerplate, etc.)

Example: When building a `pdf-editor` skill to handle queries like "Help me rotate this PDF," the analysis shows:

1. Rotating a PDF requires re-writing the same code each time
2. A `scripts/rotate_pdf.py` script would be helpful to store in the skill
3. ❌ Don't create a separate api-docs reference file - put API info in SKILL.md instead

Example: When designing a `frontend-webapp-builder` skill for queries like "Build me a todo app" or "Build me a dashboard to track my steps," the analysis shows:

1. Writing a frontend webapp requires the same boilerplate HTML/React each time
2. An `assets/hello-world/` template containing the boilerplate HTML/React project files would be helpful to store in the skill
3. ❌ Don't create a usage-examples reference file - put examples in SKILL.md instead

Example: When building a `big-query` skill to handle queries like "How many users have logged in today?" the analysis shows:

1. Querying BigQuery requires re-discovering the table schemas and relationships each time
2. One schema reference file documenting the table schemas would be helpful in the skill (ONLY because schemas are very large)
3. ❌ Don't create a separate query-examples reference file - put query examples in SKILL.md instead

To establish the skill's contents, analyze each concrete example to create a list of the reusable resources to include: scripts, references, and assets. **Default to putting everything in SKILL.md unless there's a compelling reason to separate it.**

### Step 3: Initialize the Skill

At this point, it is time to actually create the skill.

Skip this step only if the skill being developed already exists, and iteration is needed. In this case, continue to the next step.

When creating a new skill from scratch, always run the `init_skill.py` script. The script conveniently generates a new template skill directory that automatically includes everything a skill requires, making the skill creation process much more efficient and reliable.

Usage:

```bash
scripts/init_skill.py <skill-name> --path <output-directory> [--resources scripts,references,assets] [--examples]
```

Examples:

```bash
scripts/init_skill.py my-skill --path <workspace>/skills
scripts/init_skill.py my-skill --path <workspace>/skills --resources scripts,references
scripts/init_skill.py my-skill --path <workspace>/skills --resources scripts --examples
```

Where `<workspace>` is your workspace directory shown in the "Workspace" section of the system prompt.

The script:

- Creates the skill directory at the specified path
- Generates a SKILL.md template with proper frontmatter and TODO placeholders
- Optionally creates resource directories based on `--resources`
- Optionally adds example files when `--examples` is set

After initialization, customize the SKILL.md and add resources as needed. If you used `--examples`, replace or delete placeholder files.

**Important**: Always create skills in workspace skills directory (`<workspace>/skills`), NOT in project directory. Check the "Workspace" section for the actual workspace path.

### Step 4: Edit the Skill

When editing the (newly-generated or existing) skill, remember that the skill is being created for another instance of the agent to use. Include information that would be beneficial and non-obvious to the agent. Consider what procedural knowledge, domain-specific details, or reusable assets would help another agent instance execute these tasks more effectively.

#### Design Patterns

**Workflow patterns** — For complex tasks, break operations into sequential steps or conditional branches:

```markdown
# Sequential: list numbered steps with scripts
1. Analyze the form (run analyze_form.py)
2. Create field mapping (edit fields.json)
3. Fill the form (run fill_form.py)

# Conditional: guide through decision points
1. Determine the modification type:
   **Creating new content?** → Follow "Creation workflow"
   **Editing existing content?** → Follow "Editing workflow"
```

**Output patterns** — When consistent output format matters, provide a template or input/output examples in SKILL.md so the agent can follow the desired style.

#### Start with Reusable Skill Contents

To begin implementation, start with the reusable resources identified above: `scripts/`, `references/`, and `assets/` files. Note that this step may require user input. For example, when implementing a `brand-guidelines` skill, the user may need to provide brand assets or templates to store in `assets/`, or documentation to store in `references/`.

**Available Base Tools**:

The agent has access to these core tools that you can leverage in your skill:
- **bash**: Execute shell commands (use for curl, ls, grep, sed, awk, bc for calculations, etc.)
- **read**: Read file contents
- **write**: Write files
- **edit**: Edit files with search/replace

**Minimize Dependencies**:
- ✅ **Prefer bash + curl** for HTTP API calls (no Python dependencies)
- ✅ **Use bash tools** (grep, sed, awk) for text processing
- ✅ **Keep scripts simple** - if bash can do it, no need for Python (document packages/versions if Python is used)

**Important Guidelines**:
- **scripts/**: Only create scripts that will be executed. Test all scripts before including.
- **references/**: ONLY create if documentation is too large for SKILL.md (>500 lines). Most skills don't need this.
- **assets/**: Only include files used in output (templates, icons, etc.)
- **Default approach**: Put everything in SKILL.md unless there's a specific reason not to.

Added scripts must be tested by actually running them to ensure there are no bugs and that the output matches what is expected. If there are many similar scripts, only a representative sample needs to be tested to ensure confidence that they all work while balancing time to completion.

If you used `--examples`, delete any placeholder files that are not needed for the skill. Only create resource directories that are actually required.

#### Update SKILL.md

**Writing Guidelines:** Always use imperative/infinitive form.

##### Frontmatter

Write the YAML frontmatter with `name`, `description`, and optional `metadata`:

- `name`: The skill name
- `description`: This is the primary triggering mechanism for your skill, and helps the agent understand when to use the skill.
  - Include both what the Skill does and specific triggers/contexts for when to use it.
  - Keep it to one sentence under 60 characters: this harness truncates the skill index at ~57 chars + "...", so the capability and its trigger words must fit in that window. The scenario list goes in the body's `## When to Use`, which the agent reads immediately after loading.
  - Example description for a `docx` skill: "Comprehensive document creation, editing, and analysis with support for tracked changes, comments, formatting preservation, and text extraction. Use when the agent needs to work with professional documents (.docx files) for: (1) Creating new documents, (2) Modifying or editing content, (3) Working with tracked changes, (4) Adding comments, or any other document tasks"
- `metadata`: (Optional) Specify requirements and configuration
  - `requires.bins`: Required binaries (e.g., `["curl", "jq"]`)
  - `requires.env`: Required environment variables — all must be set (e.g., `["MYAPI_KEY"]`)
  - `requires.anyEnv`: Alternative environment variables — at least one must be set (e.g., `["OPENAI_API_KEY", "LINKAI_API_KEY"]`)
  - `requires.anyBins`: Alternative binaries — at least one must be present
  - `always`: Set to `true` to always load regardless of requirements
  - `emoji`: Skill icon (optional)
  - Do NOT set `category` — it defaults to `skill` and is managed by the system

**API Key Requirements**:

If your skill needs a single API key, declare it in `requires.env`:

```yaml
---
name: my-search
description: Search using MyAPI
metadata:
  requires:
    bins: ["curl"]
    env: ["MYAPI_KEY"]
---
```

If your skill supports multiple API key providers (e.g., OpenAI or LinkAI), use `requires.anyEnv`:

```yaml
---
name: my-vision
description: Analyze images using Vision API
metadata:
  requires:
    bins: ["curl"]
    anyEnv: ["OPENAI_API_KEY", "LINKAI_API_KEY"]
---
```

**Auto-enable rule**: Skills are automatically enabled when required environment variables are set, and automatically disabled when missing. No manual configuration needed.

##### Body

Write instructions for using the skill and its bundled resources.

**If your skill requires an API key**, include setup instructions in the body:

```markdown
## Setup

This skill requires an API key from [Service Name].

1. Visit https://service.com to get an API key
2. Configure it using: `env_config(action="set", key="SERVICE_API_KEY", value="your-key")`
3. Or manually add to `~/cow/.env`: `SERVICE_API_KEY=your-key`
4. Restart the agent for changes to take effect

## Usage
...
```

The bash script should check for the key and provide helpful error messages:

```bash
#!/usr/bin/env bash
if [ -z "${SERVICE_API_KEY:-}" ]; then
    echo "Error: SERVICE_API_KEY not set"
    echo "Please configure your API key first (see SKILL.md)"
    exit 1
fi

curl -H "Authorization: Bearer $SERVICE_API_KEY" ...
```

**Script Path Convention**:

When writing SKILL.md instructions, remember that:
- Skills are listed in `<available_skills>` with a `<base_dir>` path
- Scripts should be referenced as: `<base_dir>/scripts/script_name.sh`
- The AI will see the base_dir and can construct the full path

Example instruction in SKILL.md:
```markdown
## Usage

Scripts are in this skill's base directory (shown in skill listing).

bash "<base_dir>/scripts/my_script.sh" <args>
```

### Step 5: Validate (Optional)

Validate skill format:

```bash
scripts/quick_validate.py <path/to/skill-folder>
```

Example:

```bash
scripts/quick_validate.py <workspace>/skills/weather-api
```

Validation checks:
- YAML frontmatter format and required fields
- Skill naming conventions (hyphen-case, lowercase)
- Description completeness and quality
- File organization

**Note**: Validation is optional in COW. Mainly useful for troubleshooting format issues.

### Step 6: Iterate

Improve based on real usage:

1. Use skill on real tasks
2. Notice struggles or inefficiencies
3. Identify needed updates to SKILL.md or resources
4. Implement changes and test again

## Progressive Disclosure

Skills use three-level loading:

1. **Metadata** (name + description) - Always in context (~100 words)
2. **SKILL.md body** - Loaded when skill triggers (<5k words)
3. **Resources** - Loaded as needed by agent

**Best practices**:
- Keep SKILL.md under 500 lines
- Split complex content into `references/` files
- Reference these files clearly in SKILL.md

**Pattern**: For skills with multiple variants/frameworks:
- Keep core workflow in SKILL.md
- Move variant-specific details to separate reference files
- Agent loads only relevant files

Example:
```
cloud-deploy/
├── SKILL.md (workflow + provider selection)
└── references/
    ├── aws.md
    ├── gcp.md
    └── azure.md
```

When user chooses AWS, agent only reads aws.md.
