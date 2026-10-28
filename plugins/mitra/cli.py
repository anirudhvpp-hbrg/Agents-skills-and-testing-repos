"""The product's own commands: ``mitra transform`` and ``mitra internalize``.

Before the merge these were ``python -m mitra_hermes.transform`` in a separate package, which meant the
corpus and the brain were reachable only if you knew where that package was installed. They are part of
the agent now, so they hang off the same binary as everything else::

    mitra transform                read the corpus and reshape this agent (SOUL.md, skills, limits)
    mitra transform --evolve       also turn observed turns into skills
    mitra transform --revert       undo what the transform created
    mitra internalize --list       show the known corpus sources and their counts
    mitra internalize --source meetings
    mitra internalize <path> --corpus my-corpus [--client "Client Name"]

Each handler rebuilds the argv its module already parses, so there is one implementation and no second
copy of the flags to drift.
"""

from __future__ import annotations

import argparse
from typing import Any, Iterable


def _argv(ns: argparse.Namespace, flags: Iterable[str], values: Iterable[str], positionals: Iterable[str] = ()) -> list[str]:
    """Turn a parsed namespace back into argv for the module's own parser."""
    argv: list[str] = []
    for name in flags:
        if getattr(ns, name, False):
            argv.append("--" + name.replace("_", "-"))
    for name in values:
        value: Any = getattr(ns, name, None)
        if value not in (None, "", 0):
            argv += ["--" + name.replace("_", "-"), str(value)]
    for name in positionals:
        value = getattr(ns, name, None)
        if value:
            argv.append(str(value))
    return argv


def setup_transform(parser: argparse.ArgumentParser) -> None:
    """``mitra transform`` — the corpus → SOUL.md / skills / limits pass."""
    parser.add_argument("--home", default=None, help="agent home (default: HERMES_HOME or ~/.hermes)")
    parser.add_argument("--evolve", action="store_true", help="also turn observed turns into skills")
    parser.add_argument("--revert", action="store_true", help="undo generated skills and restore SOUL.md")
    parser.add_argument("--force", action="store_true", help="overwrite hand-edited skills and SOUL.md")
    parser.add_argument("--deep", default=None, help="path to '1. Deep Capabilities'")
    parser.add_argument("--mitra", default=None, help="path to 'MITRA'")
    parser.add_argument("--memory", default=None, help="path to 'MITRA Memory'")
    parser.add_argument("--json", action="store_true", help="machine-readable output")


def setup_internalize(parser: argparse.ArgumentParser) -> None:
    """``mitra internalize`` — documents into the brain shards."""
    parser.add_argument("target", nargs="?", help="a file or directory to ingest")
    parser.add_argument("--source", default=None, help="a named source from sources.json")
    parser.add_argument("--all", action="store_true", help="run every known source")
    parser.add_argument("--list", action="store_true", help="show known sources and their last run")
    parser.add_argument("--corpus", default=None, help="shard name, e.g. mitra-docs")
    parser.add_argument("--client", default=None, help="route to enterprise/<client>.db")
    parser.add_argument("--embed", action="store_true", help="also compute 256-d vectors")
    parser.add_argument("--limit", type=int, default=0, help="stop after N documents")
    parser.add_argument("--dry-run", action="store_true", help="report without writing")


def setup_organize(parser: argparse.ArgumentParser) -> None:
    """``mitra organize`` — the file half of /INTERNALIZE: classify, then move safely."""
    parser.add_argument("action", nargs="?", default="status",
                        choices=["init", "status", "scan", "plan", "apply", "rollback"],
                        help="what to do (default: status)")
    parser.add_argument("targets", nargs="*", help="paths to scan/plan, or a plan/manifest to apply")
    parser.add_argument("--limit", type=int, default=0, help="stop after N files")
    parser.add_argument("--deep", action="store_true", help="also read the head of text files")
    parser.add_argument("--out", default=None, help="where to write the plan")
    parser.add_argument("--yes", action="store_true", help="execute the plan (apply only)")
    parser.add_argument("--json", action="store_true", help="machine-readable output")


def transform_command(args: argparse.Namespace) -> int:
    from .transform import main as transform_main

    return transform_main(
        _argv(args, ("evolve", "revert", "force", "json"), ("home", "deep", "mitra", "memory")))


def internalize_command(args: argparse.Namespace) -> int:
    from .internalize import main as internalize_main

    return internalize_main(
        _argv(args, ("all", "list", "embed", "dry_run"),
              (("source", "corpus", "client", "limit")), ("target",)))


def organize_command(args: argparse.Namespace) -> int:
    from .organize import main as organize_main

    argv = [args.action] + [str(t) for t in (args.targets or [])]
    argv += _argv(args, ("deep", "yes", "json"), ("limit", "out"))
    if args.limit == 0:
        argv = [a for a in argv if a not in ("--limit", "0")]
    return organize_main(argv)

