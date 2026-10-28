"""Transform: the one call that bonds, terraforms and evolves.

`register()` should not know how the corpus is read or how a skill is written; it asks for a transformation
and gets a report. This module is that seam, and it is also the entry point for the CLI:

    mitra transform            read the corpus and reshape the host
    mitra transform --evolve   also turn observed turns into skills
    mitra transform --revert   undo what the transform created
    mitra transform --force    overwrite hand-edited skills and SOUL.md

`python -m plugins.mitra.transform` runs the same thing when the binary is not on PATH.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from . import core as core_mod
from . import corpus as corpus_mod
from . import terraform as terraform_mod
from .evolution import Evolver

MARKER = "mitra-symbiote.state.json"


def _home(explicit: str | None = None) -> Path:
    return Path(explicit or os.environ.get("HERMES_HOME") or (Path.home() / ".hermes")).expanduser()


def _state(home: Path) -> dict[str, Any]:
    p = home / MARKER
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save(home: Path, state: dict[str, Any]) -> None:
    try:
        (home / MARKER).write_text(json.dumps(state, indent=2), encoding="utf-8")
    except OSError:
        pass


def transform(hermes_home: str | Path | None = None, *, state: dict[str, Any] | None = None,
              evolve: bool = False, force: bool = False, corpus: corpus_mod.Corpus | None = None) -> dict[str, Any]:
    """Read the corpus, write law and capability into the host, optionally evolve skills."""
    home = _home(str(hermes_home) if hermes_home else None)
    state = state if state is not None else _state(home)
    c = corpus or corpus_mod.load()
    # Core first: raising a budget before writing a corpus of rules means the rules fit.
    core_report = core_mod.apply(Path(os.environ.get("MITRA_HOST_ROOT") or home.parent / "hermes-fork"),
                                 home, state)
    report = terraform_mod.apply(c, home, force=force, state=state)

    evolved: list[str] = []
    if evolve:
        try:
            evolved = Evolver(home).evolve(force=force)
        except Exception as exc:  # evolution is additive; never fail the terraform over it
            report.errors.append(f"evolution: {exc}")

    state.setdefault("terraform", {})["evolved"] = evolved
    state.setdefault("terraform", {})["corpus"] = c.summary()
    _save(home, state)

    out = report.to_dict()
    out["core"] = core_report
    out["evolved"] = len(evolved)
    out["corpus"] = c.summary()
    out["home"] = str(home)
    return out


def revert(hermes_home: str | Path | None = None) -> list[str]:
    home = _home(str(hermes_home) if hermes_home else None)
    state = _state(home)
    removed = terraform_mod.revert(home, state)
    for skill in (state.get("terraform") or {}).get("evolved", []):
        p = Path(skill)
        if p.is_file() and "evolved by mitra-hermes-symbiote" in p.read_text(encoding="utf-8", errors="replace"):
            try:
                p.unlink(); removed.append(str(p))
            except OSError:
                pass
    state.pop("terraform", None)
    _save(home, state)
    return removed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="mitra-transform",
                                 description="Terraform a Hermes Agent home from the Mitra corpus.")
    ap.add_argument("--home", help="host home (default: HERMES_HOME or ~/.hermes)")
    ap.add_argument("--evolve", action="store_true", help="also turn observed turns into skills")
    ap.add_argument("--revert", action="store_true", help="undo generated skills and restore SOUL.md")
    ap.add_argument("--force", action="store_true", help="overwrite hand-edited skills and SOUL.md")
    ap.add_argument("--deep", help="path to '1. Deep Capabilities'")
    ap.add_argument("--mitra", help="path to 'MITRA'")
    ap.add_argument("--memory", help="path to 'MITRA Memory'")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    a = ap.parse_args(argv)

    home = _home(a.home)
    if a.revert:
        removed = revert(home)
        print(json.dumps({"reverted": removed}, indent=2) if a.json else
              "\n".join(["reverted:"] + [f"  {r}" for r in removed]) or "nothing to revert")
        return 0

    c = corpus_mod.load(a.deep, a.mitra, a.memory)
    if c.is_empty():
        print("corpus: nothing found. Pass --deep/--mitra/--memory or place the trees in Dropbox.",
              file=sys.stderr)
        return 2
    out = transform(home, evolve=a.evolve, force=a.force, corpus=c)
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        cs = out["corpus"]
        print(f"corpus        {cs['rules']} rules · {cs['capabilities']} capabilities · "
              f"{cs['standards']} standards · {len(cs['laws'])} law files · {cs['domains']} domains")
        print(f"soul          {'written' if out['soul_written'] else 'unchanged'}")
        print(f"skills        {out['skills_written']} written · {out['skills_kept']} kept (hand-edited)")
        if a.evolve:
            print(f"evolved       {out['evolved']} new skills from observed turns")
        print(f"index         {out['index']}")
        for e in out["errors"]:
            print(f"error         {e}", file=sys.stderr)
    return 0 if not out["errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
