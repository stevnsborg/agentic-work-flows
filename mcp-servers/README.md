# MCP servers

Each folder here is a self-contained MCP server that ships in the `awf` plugin.

- `<name>/mcp.json` is the server's entry for the plugin's `.mcp.json`: an object with one key, the server name. Use `${CLAUDE_PLUGIN_ROOT}/mcp-servers/<name>` for paths.
- `scripts/link.py` copies each server (minus tests, virtualenvs and caches) to `plugin/mcp-servers/<name>/` and merges every `mcp.json` into `plugin/.mcp.json`.
- `scripts/validate.py` checks that every server folder has a valid `mcp.json`.

| Server | What it does |
| --- | --- |
| [`pyabf`](pyabf/README.md) | Inspect and plot `.abf` electrophysiology recordings with pyABF. Needs `uv`. |
