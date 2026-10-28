"""Mitra Hermes — identity, memory, terraform, core limits and evolution, bundled with the agent.

This directory is imported by the host as a package (``hermes_plugins.mitra``), so every sibling module is
reachable through a relative import. The public surface is `register`, which the host calls with its
PluginContext on every start: memory tools, the `mitra transform` / `mitra internalize` commands, and the
identity bond (skin, memory provider, SOUL.md).
"""

from __future__ import annotations

__version__ = "1.0.0"

from .plugin import register

__all__ = ["__version__", "register"]
