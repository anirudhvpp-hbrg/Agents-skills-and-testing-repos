# Estate notes relocated from MEMORY.md (2026-10-21)

These entries were always loaded before notes rewrite 1. They now load with this skill. Text is verbatim;
the always-loaded summary, where one exists, is named on each entry. Facts may be stale: check before acting.

## Former MEMORY.md #21 (summary now in: #repo)

GitHub repo anirudhvpp-hbrg/mitra-hermes-agent is cloned at C:\Users\aniru\Documents\MitraHermes\hermes-fork (branch main), and that clone is the staging base for the MITRA rename. Pushes authenticate through Git Credential Manager (no gh CLI installed, and the browser is NOT logged in to GitHub so private repo pages 404 there); commits are authored as "Mitra Hermes <mitra@localhost>" (no global git identity set).

## Former MEMORY.md #26 (summary now in: #mcp)

GitHub MCP server v2.0.2 (official Go binary github-mcp-server.exe) is installed at C:\Users\aniru\Documents\MitraData\MitraHermesAgent\bin\github-mcp-server\ and registered in the default profile's config.yaml as mcp_servers.github (stdio, 50 tools, tool names mcp__github__*). Auth = GITHUB_PERSONAL_ACCESS_TOKEN: ${GITHUB_MCP_TOKEN}, a GCM OAuth token (gho_, scopes gist/repo/workflow) stored in HERMES_HOME/.env — no Copilot entitlement needed; swap in a PAT if it 401s. The 'github' name is NOT in the manage_connections MCP catalog (only gitlab is); it was added with `mitra mcp add`. The `mcp` SDK had to be uv-pip installed into the staging venv. MCP stdio children get a filtered env (no proxy vars) but DO get SystemRoot/WINDIR/TEMP on Windows, which Go DNS needs.

## Former MEMORY.md #31 (summary now in: none)

Git estate under C:\Users\aniru (audited 2026-10-19): 58 working trees — 24 with GitHub origins, 33 with none, 1 pointing at a dead macOS Dropbox path (MITRA-v4). MITRA-hermes is cloned 3x (MitraHermes/repo, Dropbox/Mitra Hermes, Documents/Codex/2026-10-18/rev/mitra-review-20261019); MitraHermes/mitra-symbiote still points at an origin deleted on GitHub; ~20 trees are duplicate/backup copies of the MITRA memory tree; 14 have bare or empty .git. git remote/status over Dropbox- or OneDrive-backed repos can take minutes per repo (cloud placeholders), so repo-wide scans must run in the background.
