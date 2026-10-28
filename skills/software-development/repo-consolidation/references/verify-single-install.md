# Verify a single-install bundle without the companion installed

Two checks. Run both — each can pass while the product is broken.

## 1. Hide the companion at the discovery layer (cheap, on this machine)

Simulate "the old distribution was never installed" instead of uninstalling it from the live environment:

```python
import importlib.metadata as im

_orig = im.entry_points


def _patched(*a, **k):
    eps = _orig(*a, **k)
    return type(eps)([e for e in eps if "<companion_pkg_name>" not in (e.value or "")])


im.entry_points = _patched          # before importing the host's plugin/provider loaders
```

Then drive the host's own discovery, not your own imports, and assert each of these:

- the bundled plugin directory is found and loaded with `error is None`;
- the bundled data provider is discovered as bundled, instantiates, and exposes its tool schemas;
- those tools are registered exactly once;
- the config the load writes equals the shipped defaults (print it and compare).

Use a throwaway home (empty temp dir) for `HOME`/`HERMES_HOME`: a plugin load may write config, a persona/
SOUL file and skins, and you do not want that in the live home.

## 2. Clean room from the public remote (slow, proves the push)

```bash
git clone --depth 1 <remote-url> repo && cd repo
uv venv --python 3.13 .venv && uv pip install --python .venv -e .
```

- Assert the installed distribution list contains **only** the product name, never the companion.
- Acceptance signature — every line has an expected string, not a vibe: version banner, `skin list` shows the
  product skin as `builtin` and marked active, `plugins list` shows the plugin `enabled` with source
  `bundled`, the memory/provider status command shows the product provider `available`.
- Prove the data path with a round trip, not a listing: write one row through the provider/tool, search for
  it, and see it returned.
- Isolate state: point `HERMES_HOME` and any store-root env var at the scratch tree. Afterwards delete that
  tree — and the path the shell may have rewritten (an MSYS `/tmp/x` handed to a native binary can land on
  `C:\tmp\x`; clean both).

## After both pass

- Re-run check 1 against the live environment, then restart the long-running process (gateway) so its imports
  come from the new tree, and grep its log for the plugin's load/bind line.
- Separate evidence from requests: remote mutations that need a credential the machine does not hold are the
  user's decision. Say which checks passed, which need their action, and never report a blocked step as done.
