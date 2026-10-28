#!/usr/bin/env python
"""Probe a configured Hermes MCP server without restarting the agent.

Run with the SAME interpreter that runs Hermes (the venv the `mitra`/`hermes`
launcher points at) so `hermes_cli` and `tools.*` import:

    PY="$(dirname "$(command -v mitra)")/python"
    "$PY" scripts/mcp_stdio_probe.py github
    "$PY" scripts/mcp_stdio_probe.py github --tool get_me
    "$PY" scripts/mcp_stdio_probe.py github --tool list_issues \
        --args '{"owner":"o","repo":"r","state":"OPEN"}'

It exercises the real agent path, not a hand-rolled approximation:
  * _resolve_mcp_server_config()  -> ${VAR} placeholders resolved from $HERMES_HOME/.env
  * _build_safe_env()             -> the same filtered child environment
Then: initialize -> tools/list -> optional tools/call. Exit 1 on any failure,
so a green run is usable as a verification gate.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time


def load_server(name: str) -> dict:
    home = os.environ.get("HERMES_HOME") or os.path.expanduser("~/.hermes")
    cfg_path = os.path.join(home, "config.yaml")
    try:
        import yaml
    except ImportError:
        sys.exit("pyyaml missing in this interpreter; run with the Hermes venv python")
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    servers = cfg.get("mcp_servers") or {}
    if name not in servers:
        sys.exit(f"no mcp_servers.{name} in {cfg_path}; configured: {sorted(servers)}")
    return servers[name]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("name", help="mcp_servers key, e.g. github")
    ap.add_argument("--tool", help="tool name to call after discovery")
    ap.add_argument("--args", default="{}", help="JSON object of tool arguments")
    ap.add_argument("--timeout", type=float, default=60.0)
    a = ap.parse_args()

    try:
        from hermes_cli.env_loader import load_hermes_dotenv
        from hermes_cli.mcp_config import _resolve_mcp_server_config
        from tools.mcp_tool_config import _build_safe_env
    except ImportError as exc:
        sys.exit(f"cannot import Hermes: {exc} (run with the Hermes venv python)")

    load_hermes_dotenv()
    cfg = _resolve_mcp_server_config(load_server(a.name))
    if not cfg.get("command"):
        sys.exit(f"{a.name} is not a stdio server (no 'command'); probe it via `mcp test`")

    import subprocess

    env = _build_safe_env(cfg.get("env"))
    proc = subprocess.Popen(
        [cfg["command"], *(cfg.get("args") or [])],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        env=env, text=True, encoding="utf-8", bufsize=1,
    )

    def send(obj: dict) -> None:
        proc.stdin.write(json.dumps(obj) + "\n")
        proc.stdin.flush()

    def read_until(msg_id: int, timeout: float) -> dict | None:
        deadline = time.time() + timeout
        while time.time() < deadline:
            line = proc.stdout.readline()
            if not line:
                err = proc.stderr.read()[:400] if proc.stderr else ""
                print(f"server exited before reply; stderr: {err}")
                return None
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            if msg.get("id") == msg_id:
                return msg
        print(f"timeout waiting for id={msg_id}")
        return None

    try:
        send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2024-11-05", "capabilities": {},
            "clientInfo": {"name": "hermes-mcp-probe", "version": "0"}}})
        init = read_until(1, a.timeout)
        if init is None:
            return 1
        info = (init.get("result") or {}).get("serverInfo") or {}
        print(f"connected: {info.get('name')} {info.get('version')}")
        send({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})

        send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        lst = read_until(2, a.timeout)
        if lst is None:
            return 1
        tools = (lst.get("result") or {}).get("tools") or []
        print(f"tools: {len(tools)}")
        print("  " + ", ".join(t.get("name", "?") for t in tools[:12]) + (" ..." if len(tools) > 12 else ""))
        if not tools:
            return 1

        if a.tool:
            try:
                args = json.loads(a.args)
            except json.JSONDecodeError as exc:
                sys.exit(f"--args is not valid JSON: {exc}")
            send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                  "params": {"name": a.tool, "arguments": args}})
            res = read_until(3, a.timeout)
            if res is None:
                return 1
            result = res.get("result") or {}
            text = "".join(c.get("text", "") for c in result.get("content") or [])
            print(f"{a.tool} isError={result.get('isError')}")
            print(text[:1200])
            if res.get("error"):
                print("rpc error:", res["error"])
                return 1
            return 1 if result.get("isError") else 0
        return 0
    finally:
        proc.terminate()


if __name__ == "__main__":
    sys.exit(main())
