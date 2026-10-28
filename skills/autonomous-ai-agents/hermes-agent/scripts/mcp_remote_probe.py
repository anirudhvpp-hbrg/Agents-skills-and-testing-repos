#!/usr/bin/env python3
"""Prove a configured HTTP/OAuth MCP server really answers, without the MCP SDK.

Speaks raw JSON-RPC over streamable HTTP (initialize -> notifications/initialized
-> tools/list -> optional tools/call). stdlib only, so it runs on any interpreter
and is immune to mcp.client.streamable_http API churn.

Usage:
    python mcp_remote_probe.py <server-name>                     # connect + list tools
    python mcp_remote_probe.py <server-name> --tools-like who    # filter the tool list
    python mcp_remote_probe.py <server-name> --tool who_am_i     # real authenticated call
    python mcp_remote_probe.py <server-name> --tool search --args '{"query": "roadmap"}'

Reads the endpoint from $HERMES_HOME/config.yaml (mcp_servers.<name>.url) and the
bearer token from $HERMES_HOME/mcp-tokens/<name>.json (written by `mcp login`).
Header values in config of the form ${VAR} are resolved from $HERMES_HOME/.env,
then the process environment.

Exit codes: 0 ok | 2 usage/config | 3 transport or auth | 4 tool returned isError.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

PROTOCOL_VERSION = os.environ.get("MCP_PROTOCOL_VERSION", "2025-06-18")
_VAR = re.compile(r"\$\{([A-Za-z0-9_]+)\}")


def hermes_home() -> Path:
    if os.environ.get("HERMES_HOME"):
        return Path(os.environ["HERMES_HOME"])
    local = os.environ.get("LOCALAPPDATA")
    if local and (Path(local) / "MitraHermesAgent").is_dir():
        return Path(local) / "MitraHermesAgent"
    return Path.home() / ".hermes"


def read_dotenv(home: Path) -> dict:
    env = {}
    path = home / ".env"
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def expand(value, dotenv: dict) -> str:
    return _VAR.sub(lambda m: dotenv.get(m.group(1)) or os.environ.get(m.group(1), ""), str(value))


def load_server(home: Path, name: str):
    cfg_path = home / "config.yaml"
    if not cfg_path.exists():
        sys.exit(f"[2] no config.yaml at {cfg_path}")
    try:
        import yaml
    except ImportError:
        sys.exit("[2] PyYAML missing for this interpreter; run with the Hermes venv python")
    servers = (yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}).get("mcp_servers") or {}
    if name not in servers:
        sys.exit(f"[2] '{name}' is not under mcp_servers — check `hermes mcp list`")
    entry = servers[name] or {}
    if not entry.get("url"):
        sys.exit(f"[2] '{name}' is a stdio server — use scripts/mcp_stdio_probe.py instead")
    if entry.get("enabled") is False:
        print(f"warning: '{name}' is disabled in config", file=sys.stderr)
    dotenv = read_dotenv(home)
    headers = {k: expand(v, dotenv) for k, v in (entry.get("headers") or {}).items()}
    return entry["url"], headers


def bearer_token(home: Path, name: str):
    path = home / "mcp-tokens" / f"{name}.json"
    if not path.exists():
        return None
    try:
        return (json.loads(path.read_text(encoding="utf-8")) or {}).get("access_token")
    except (OSError, ValueError):
        return None


class Rpc:
    def __init__(self, url: str, headers: dict, timeout: float):
        self.url = url
        self.headers = headers
        self.timeout = timeout
        self._id = 0
        self.session = None

    def _post(self, payload: dict, want_result: bool = True):
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": PROTOCOL_VERSION,
        }
        headers.update(self.headers)
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        request = urllib.request.Request(
            self.url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
        try:
            response = urllib.request.urlopen(request, timeout=self.timeout)
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:400]
            sys.exit(f"[3] HTTP {exc.code} from {self.url}\n{body}")
        except urllib.error.URLError as exc:
            sys.exit(f"[3] cannot reach {self.url}: {exc.reason}")
        hdrs = {k.lower(): v for k, v in response.headers.items()}
        if not self.session and hdrs.get("mcp-session-id"):
            self.session = hdrs["mcp-session-id"]
        raw = response.read().decode("utf-8", errors="replace")
        if not want_result or not raw.strip():
            return None
        if raw.lstrip().startswith("{"):
            return json.loads(raw)
        for line in raw.splitlines():          # SSE frames: keep the one for our id
            if not line.startswith("data:"):
                continue
            chunk = line[5:].strip()
            if not chunk:
                continue
            try:
                obj = json.loads(chunk)
            except ValueError:
                continue
            if obj.get("id") == self._id:
                return obj
        return None

    def notify(self, method: str) -> None:
        self._post({"jsonrpc": "2.0", "method": method}, want_result=False)

    def call(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        out = self._post({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params or {}})
        if out is None:
            sys.exit(f"[3] no JSON-RPC response for {method}")
        if "error" in out:
            sys.exit(f"[3] {method} failed: {out['error']}")
        return out.get("result") or {}


def main() -> int:
    ap = argparse.ArgumentParser(description="Probe a configured HTTP MCP server over raw JSON-RPC.")
    ap.add_argument("name", help="mcp_servers key, e.g. dropbox")
    ap.add_argument("--tool", help="tool name to call after discovery")
    ap.add_argument("--args", default="{}", help="JSON object of tool arguments")
    ap.add_argument("--tools-like", help="only print discovered tools containing this substring")
    ap.add_argument("--timeout", type=float, default=120.0)
    args = ap.parse_args()

    home = hermes_home()
    url, headers = load_server(home, args.name)
    token = bearer_token(home, args.name)
    if token:
        headers.setdefault("Authorization", f"Bearer {token}")
    elif "Authorization" not in headers:
        print(f"note: no token at {home / 'mcp-tokens' / (args.name + '.json')} — "
              f"run: mcp login {args.name}", file=sys.stderr)

    rpc = Rpc(url, headers, args.timeout)
    init = rpc.call("initialize", {
        "protocolVersion": PROTOCOL_VERSION,
        "capabilities": {},
        "clientInfo": {"name": "mitra-mcp-remote-probe", "version": "1.0"},
    })
    info = init.get("serverInfo") or {}
    print(f"endpoint : {url}")
    print(f"server   : {info.get('name', '?')} {info.get('version', '')}".rstrip())
    try:
        rpc.notify("notifications/initialized")
    except SystemExit:
        pass

    tools = rpc.call("tools/list", {}).get("tools") or []
    names = [t.get("name", "?") for t in tools]
    print(f"tools    : {len(names)}")
    shown = [n for n in names if args.tools_like.lower() in n.lower()] if args.tools_like else names
    for name in shown:
        print(f"  - {name}")

    if not args.tool:
        return 0
    print(f"\ncalling  : {args.tool}")
    try:
        payload = json.loads(args.args)
    except ValueError:
        sys.exit(f"[2] --args is not valid JSON: {args.args}")
    result = rpc.call("tools/call", {"name": args.tool, "arguments": payload})
    for block in result.get("content") or []:
        print(str(block.get("text", block))[:2000])
    if result.get("isError"):
        print("isError  : True", file=sys.stderr)
        return 4
    print("isError  : False")
    return 0


if __name__ == "__main__":
    sys.exit(main())
