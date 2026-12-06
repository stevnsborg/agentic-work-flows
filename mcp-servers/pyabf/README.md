# pyabf-mcp

An MCP server that plots Axon Binary Format (`.abf`) electrophysiology recordings with [pyABF](https://github.com/swharden/pyABF) (MIT). It runs locally over stdio and ships in the `awf` plugin, so Claude Code starts it automatically once the plugin is installed.

## Tools

| Tool | What it does |
| --- | --- |
| `abf_list_files` | List `.abf` files in a folder (optionally recursive) with size and modified time. |
| `abf_info` | Protocol, date, sample rate, sweep count/length, channels and units, DAC outputs, tags. |
| `abf_plot_sweeps` | One channel across sweeps, as `overlay`, `stacked` or `continuous` (absolute time, tags marked). Time window, baseline subtraction, command-waveform panel. |
| `abf_plot_channels` | All (or chosen) channels of one sweep in stacked panels with a shared time axis. |

Plot tools return a short caption and a PNG. Pass `save_to` (a `.png` path) to also write the image; existing files are only replaced with `overwrite: true`. Long traces are min/max decimated to 8,000 points so spikes stay visible. Sweeps and channels are 0-based; times are seconds.

The server only reads `.abf` files and only writes PNGs you ask for.

## Requirements

[uv](https://docs.astral.sh/uv/) on your `PATH`. The plugin starts the server with `uv run --frozen`, which builds a virtualenv from `uv.lock` on first launch (Python ≥ 3.10, mcp 2.x, pyabf, matplotlib, numpy).

## Configuration

| Env var | Effect |
| --- | --- |
| `PYABF_MCP_ROOTS` | Optional. `os.pathsep`-separated folders (`:` on macOS/Linux, `;` on Windows). When set, every path read or written must be inside one of them. |

To set it for the plugin's server, add it to the `env` of your own settings or run the server manually (below).

## Run it outside the plugin

```bash
cd mcp-servers/pyabf
uv run pyabf-mcp            # stdio server
```

Add it to another MCP client, e.g. Claude Desktop:

```json
{
  "mcpServers": {
    "pyabf": {
      "command": "uv",
      "args": ["run", "--frozen", "--directory", "/path/to/agentic-work-flows/mcp-servers/pyabf", "pyabf-mcp"],
      "env": { "PYABF_MCP_ROOTS": "/path/to/recordings" }
    }
  }
}
```

## Develop

```bash
cd mcp-servers/pyabf
uv run pytest
```

Tests build synthetic ABF files with `pyabf.abfWriter` and call the tools through an in-process MCP client. After changing anything here, run `python3 scripts/link.py && python3 scripts/validate.py` from the repo root so `plugin/` picks it up.

`mcp.json` is this server's entry for the plugin's `.mcp.json`; `link.py` merges it in. `${CLAUDE_PLUGIN_ROOT}` there points at the installed `plugin/` folder.
