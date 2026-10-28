"""Bundled memory provider: MitraSQL — the sharded SQLite brain.

The host discovers a bundled provider from this directory and imports it as ``plugins.memory.mitrasql``.
It must therefore be self-contained: importing the sibling plugin package (``hermes_plugins.mitra``) fails
when the memory providers are loaded on their own, which is exactly how discovery probes them.

The implementation lives in the plugin package; this shim loads it by path so both loading orders work.
"""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path


def _implementation():
    """The plugin package's memory module, imported by path once and cached."""
    mod_name = "mitra_sql_memory_impl"
    if mod_name in sys.modules:
        return sys.modules[mod_name]
    root = Path(__file__).resolve().parents[2] / "mitra"
    # memory.py imports `.shards` and `.graph`, so give it a package to sit in.
    pkg_name = "_mitra_bundle"
    if pkg_name not in sys.modules:
        pkg = types.ModuleType(pkg_name)
        pkg.__path__ = [str(root)]  # type: ignore[attr-defined]
        sys.modules[pkg_name] = pkg
    spec = importlib.util.spec_from_file_location(f"{pkg_name}.memory", root / "memory.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


class MitraSQLProvider(_implementation().MitraSQLProvider):  # type: ignore[misc]
    """The bundled provider. A subclass so the ABC check in the loader sees a local class."""


# older hosts and configs still refer to this name
MemLanceProvider = MitraSQLProvider

PROVIDER = MitraSQLProvider


def register(ctx) -> None:
    """Provider entry point for hosts that load providers through register(ctx)."""
    ctx.register_memory_provider(MitraSQLProvider())


__all__ = ["PROVIDER", "MemLanceProvider", "MitraSQLProvider", "register"]
