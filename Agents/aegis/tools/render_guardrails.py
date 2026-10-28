"""Render library/rules/GUARDRAILS.md from guardrails.json. Usage: python3 render_guardrails.py [--check]"""
import sys
from pathlib import Path

import guardrails

OUT = guardrails.REGISTRY.parent / "GUARDRAILS.md"


def render(reg: list[dict]) -> str:
    head = ["# Guardrail registry (G01 to G40)\n",
            "Generated from `rules/guardrails.json`; edit the JSON, then re-run `python3 ../aegis/tools/render_guardrails.py`. Status: *adopted* = taken as written, *adopted-modified* = taken with changes for AEGIS. **Code** names the function that checks it; `-` means it is a behavioral rule enforced by the spec and the eval scenarios, not by code.\n",
            "| ID | Name | Rule | Prevents | Source | AEGIS | Status | Code |", "|---|---|---|---|---|---|---|---|"]
    keys = ("id", "name", "rule", "prevents", "source", "aegis", "status", "impl")
    rows = ["| " + " | ".join(str(r[k]).replace("|", "/") for k in keys) + " |" for r in reg]
    return "\n".join(head + rows) + "\n"


if __name__ == "__main__":
    text = render(guardrails.load_registry())
    if "--check" in sys.argv:
        sys.exit(0 if Path(OUT).read_text(encoding="utf-8") == text else 1)
    Path(OUT).write_text(text, encoding="utf-8")
