"""Core: lift the host's own limits, in the host's own configuration.

The symbiote is not a wrapper that reimplements the agent; it is a bond that changes what the agent is
allowed to be. That means editing the host's config — and, where a limit is compiled into behaviour rather
than read from config, patching that constant in the host source with a recorded, revertible edit.

Every limit below was found by reading the host, and each one is real:

    memory.memory_char_limit   2200  the curated MEMORY.md budget — the "2k words is useless" cap. The 2200
                                     and 1375 defaults are ~800 and ~500 tokens of memory against a 1M-token
                                     window. Raised to 24k / 8k, which is still under 4% of the window.
    memory.user_char_limit     1375  the USER.md profile budget. Raised to 8000.
    tools.result_chars         2500  how much of a tool result is shown to the model. A 2.5k window over a
                                     large file silently hides the part that mattered. Raised to 16000.
    agent.max_iterations       16    background-review iterations. A review that runs out of steps reports a
                                     partial verdict as if it were complete. Raised to 64.

Patch discipline
    A source patch is applied only when the exact original line is present, the file is backed up beside
    itself as `<name>.pre-symbiote`, and the substitution is recorded with its line so `revert` restores it.
    Nothing is patched blind: if the line has moved or changed, the patch is skipped and reported.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

logger = logging.getLogger("mitra_hermes.core")

# --------------------------------------------------------------------------- config limits

CONFIG_LIMITS: dict[str, Any] = {
    # ~24k chars is ~8.7k tokens: generous for curated memory, still trivial against a 1M window.
    "memory.memory_char_limit": 24000,
    "memory.user_char_limit": 8000,
    # Tool output shown to the model per call.
    "tools.result_chars": 16000,
    # A background review that runs out of steps reports a partial verdict as complete.
    "agent.review_max_iterations": 64,
}

# --------------------------------------------------------------------------- source patches

def _patch(root: Path, rel: str, old: str, new: str, why: str) -> tuple[bool, str]:
    """Replace `old` with `new` in `root/rel`, exactly once, with a backup. (applied, message)."""
    path = root / rel
    if not path.is_file():
        return False, f"{rel}: not found"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return False, f"{rel}: unreadable ({exc})"
    if new in text and old not in text:
        return False, f"{rel}: already patched"
    if old not in text:
        return False, f"{rel}: original line not found (host changed upstream)"
    backup = path.with_suffix(path.suffix + ".pre-symbiote")
    if not backup.is_file():
        try:
            backup.write_text(text, encoding="utf-8")
        except OSError as exc:
            return False, f"{rel}: cannot write backup ({exc})"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    logger.info("patched %s: %s", rel, why)
    return True, f"{rel}: patched"


# Each entry: (file, original, replacement, why). The original strings are copied verbatim from the host source,
# so a mismatch means upstream moved and the patch is skipped rather than guessed.
PATCHES: list[tuple[str, str, str, str]] = [
    ("agent/background_review.py",
     "_REVIEW_MAX_ITERATIONS = 16",
     "_REVIEW_MAX_ITERATIONS = 64  # mitra: a review cut short reports a partial verdict as complete",
     "background review gets 64 iterations instead of 16"),
    ("tools/memory_tool_store.py",
     "def __init__(self, memory_char_limit: int = 2200, user_char_limit: int = 1375, *,",
     "def __init__(self, memory_char_limit: int = 24000, user_char_limit: int = 8000, *,",
     "memory floor raised from 2200/1375 chars to 24000/8000 for a store built without config"),
    ("hermes_cli/config_defaults.py",
     '"memory_char_limit": 2200,   # ~800 tokens at 2.75 chars/token',
     '"memory_char_limit": 24000,  # mitra: ~8.7k tokens; the 2200 default is 0.2% of a 1M window',
     "default memory budget raised"),
    ("hermes_cli/config_defaults.py",
     '"user_char_limit": 1375,     # ~500 tokens at 2.75 chars/token',
     '"user_char_limit": 8000,     # mitra: ~2.9k tokens for the user profile',
     "default user-profile budget raised"),
    ("agent/agent_init.py",
     'memory_char_limit=mem_config.get("memory_char_limit", 2200),',
     'memory_char_limit=mem_config.get("memory_char_limit", 24000),',
     "agent default memory budget raised"),
    ("agent/agent_init.py",
     'user_char_limit=mem_config.get("user_char_limit", 1375),',
     'user_char_limit=mem_config.get("user_char_limit", 8000),',
     "agent default user budget raised"),
]

# --------------------------------------------------------------------------- config writing

def _load_yaml(path: Path) -> dict[str, Any]:
    """The host's YAML config, or {} when it is absent or unreadable.

    ``hermes_yaml`` (ruamel) rather than PyYAML: PyYAML is only a transitive dependency, so the
    bare ``import yaml`` silently disabled every caller of this helper on hosts without it.
    """
    try:
        import hermes_yaml as yaml

        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError, yaml.YAMLError):
        return {}


def _save_yaml(path: Path, data: dict[str, Any]) -> None:
    import hermes_yaml as yaml

    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
    os.replace(tmp, path)


def apply_config(hermes_home: Path, state: dict[str, Any]) -> dict[str, Any]:
    """Raise the configured limits, recording the previous values once."""
    cfg_path = hermes_home / "config.yaml"
    cfg = _load_yaml(cfg_path)
    changed: dict[str, Any] = {}
    previous = state.setdefault("previous", {})
    for dotted, value in CONFIG_LIMITS.items():
        table, key = dotted.split(".", 1)
        node = cfg.get(table)
        if not isinstance(node, dict):
            node = {}
            cfg[table] = node
        if node.get(key) != value:
            previous.setdefault(dotted, node.get(key))
            node[key] = value
            changed[dotted] = value
    if changed:
        _save_yaml(cfg_path, cfg)
    return changed


def apply_patches(root: Path, state: dict[str, Any]) -> dict[str, Any]:
    """Patch the host's source limits. Skips anything that does not match exactly."""
    applied: list[str] = []
    skipped: list[str] = []
    done = state.setdefault("patches", {})
    for rel, old, new, why in PATCHES:
        if done.get(f"{rel}::{old[:40]}"):
            continue
        ok, msg = _patch(root, rel, old, new, why)
        (applied if ok else skipped).append(msg)
        if ok:
            done[f"{rel}::{old[:40]}"] = {"file": rel, "why": why}
    return {"applied": applied, "skipped": skipped}


def revert_patches(root: Path, state: dict[str, Any]) -> list[str]:
    """Restore every file the symbiote patched, from its .pre-symbiote backup."""
    restored: list[str] = []
    for entry in (state.get("patches") or {}).values():
        rel = entry.get("file")
        if not rel:
            continue
        path = root / rel
        backup = path.with_suffix(path.suffix + ".pre-symbiote")
        if backup.is_file():
            try:
                path.write_text(backup.read_text(encoding="utf-8"), encoding="utf-8")
                restored.append(f"{rel} (restored)")
            except OSError as exc:
                logger.warning("could not restore %s: %s", rel, exc)
    state.pop("patches", None)
    return restored


def apply(root: Path, hermes_home: Path, state: dict[str, Any]) -> dict[str, Any]:
    """Config first, then source. Both are recorded for revert."""
    out = {"config": apply_config(hermes_home, state)}
    patched = apply_patches(root, state)
    out.update(patched)
    return out


def describe() -> dict[str, Any]:
    """What the symbiote changes about the host's limits, for `--explain`."""
    return {"config": CONFIG_LIMITS,
            "patches": [{"file": r, "why": w} for r, _o, _n, w in PATCHES]}
