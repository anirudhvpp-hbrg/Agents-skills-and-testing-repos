---
name: repo-consolidation
description: "Use when merging a companion repo into the product repo."
version: 1.0.0
author: Mitra Hermes
license: MIT
metadata:
  hermes:
    tags: [git, repos, packaging, plugins, install, consolidation]
    category: software-development
---

# Repo consolidation — one product, one install

## When to Use

- Two repos describing one product: a host/agent plus a "layer", plugin, theme or memory package.
- The user calls the second repo redundant, asks to merge it in, or asks for the product to "run as one from
  the start" — including when the code was already moved in and it still behaves like an add-on.
- A companion package must stop being a pip install / plugin-enable step before the product works.
- A repo has to be retired, archived or removed once its content lives somewhere else.

The class: repo B (a companion package, plugin, theme, or "layer") must stop being a second install and become
part of repo A, so a fresh clone of A is the whole product. **Moving the code is not the merge** — B's files
can already be vendored into A while the product still behaves like an add-on. The merge is finished only
when behaviour, defaults, commands, docs and a clean-room install all come from A alone.

## Procedure

### 1. Inventory before moving anything

- Uncommitted work in A is part of the merge: `git -C A status --short`.
- Diff the trees instead of assuming nothing is shared:
  `for f in $(git -C B ls-files); do diff -q "B/$f" "A/<target>/$f"; done` — then read the files that
  differ, not just the list. A prior pass may have vendored most of B already (check `git -C A log -- <target>`).
- Grep A for the retired import/dist name (`<companion_pkg>`, old module paths, `python -m old.pkg` inside
  docstrings and loggers). Every hit is broken by the move and must be rewritten, not left for a reader to
  trip over.

### 2. Move the code into A's own conventions

- Host conventions win over B's: the host's bundled-plugin directory + manifest, its YAML wrapper instead of a
  raw `import yaml`, relative imports inside the package, provider discovered by directory name.
- **Entry points are the trap.** If A loads a bundled plugin by scanning a directory, B's
  `importlib.metadata` entry points are now a *second* registration of the same plugin and its tools. Ship a
  migration note telling anyone who installed the old distribution to uninstall it, and prove the result by
  asserting the installed distribution list.

### 3. Move the BEHAVIOUR to defaults, not to a runtime bond  ← the step that gets missed

- Anything B wrote into user config on load (skin, provider id, enabled-plugin list, numeric limits) becomes a
  default in A's config module; static assets (skins/themes) become built-ins in A's own registry. A fresh
  install must be branded and configured **before any of B's code runs** — a bond that fires on first load is
  a fallback, not the design, and it fails silently when the plugin does not load.
- If B's surface was `python -m B.<mod>`, register it on A's binary (`ctx.register_cli_command`) **and** add it
  to the static `--help` block. Registered subcommands work while being invisible in help.

### 4. Rewrite the docs for ONE component

A's README answers: what the product is, the single install path, and a table of what the layer adds and where
it lives. B's INSTALL becomes A's `INSTALL.md`, rewritten for one package. Do not leave B's "install this,
then enable that" steps in any file that is still read.

### 5. Tombstone B

B's README becomes a pointer: the new home, a file-by-file map of where each piece went, the uninstall command
for the old distribution, and a plain statement that issues there will not be actioned. Keep the history — it
is the evidence the merge preserved the work.

### 6. Verify as a stranger, then push A, then mark B read-only

See `references/verify-single-install.md` for the two checks (hide the companion at the discovery layer; clean
room from the public remote). Push, then confirm `git ls-remote origin main` matches local `HEAD` before
telling the user the merge is done.

## Pitfalls

- **Do not trust "the code is already merged."** The test is behavioural: with the companion distribution
  absent, does a fresh clone still get its identity, its data backend and its commands? If any of them appears
  only after a plugin loads and rewrites config, the merge is cosmetic.
- **Two registrations are silent.** Duplicate entry points raise nothing — you get two copies of each tool and
  the later loader wins. Assert the distribution set explicitly.
- **A retired module path in a docstring is a bug report waiting to happen.** `python -m old.pkg.mod` is what a
  reader runs next, and it raises `ModuleNotFoundError` after the move.
- **State exactly what preserves the history** when a repo is to be removed (merged target commits, the local
  clone, tags) — the user is deciding whether "remove the repo" loses anything.
- **Remote state you cannot read is not success.** A private repo returns 404 to an unsigned browser; an API
  403 is not a missing repo. Report which checks are real evidence and which need the user's credential.
