"""MCP server exposing pyABF plotting as tools. Runs over stdio."""

from __future__ import annotations

from typing import Annotated, Any

from mcp.server.mcpserver import Image, MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations
from pydantic import Field

from . import __version__, core

INSTRUCTIONS = """\
Plots Axon Binary Format (.abf) electrophysiology recordings with pyABF.
Typical flow: abf_list_files to find recordings, abf_info to learn the sweep count,
channels, units and protocol, then abf_plot_sweeps (one channel, many sweeps) or
abf_plot_channels (one sweep, many channels). Times are in seconds. Sweeps and channels
are 0-based. Plots come back as PNG images; pass save_to to also write the PNG to disk."""

mcp = MCPServer("pyabf", version=__version__, instructions=INSTRUCTIONS)

READ_ONLY = ToolAnnotations(read_only_hint=True, idempotent_hint=True, open_world_hint=False)
# Plot tools only write a file when save_to is given, and never overwrite unless asked.
PLOT = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=True, open_world_hint=False)

Path_ = Annotated[str, Field(description="Path to a .abf file. ~ is expanded.")]
TStart = Annotated[float | None, Field(description="Start of the time window in seconds (omit for start).")]
TEnd = Annotated[float | None, Field(description="End of the time window in seconds (omit for end).")]
Title = Annotated[str | None, Field(description="Plot title. Defaults to file ID and protocol.")]
Width = Annotated[float, Field(description="Figure width in inches (3-20).")]
Dpi = Annotated[int, Field(description="Resolution, 50-300. Pixel size is capped at 4000 per side.")]
SaveTo = Annotated[str | None, Field(description="Optional .png path to also write the image to.")]
Overwrite = Annotated[bool, Field(description="Allow save_to to replace an existing file.")]


def _guard(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except core.AbfError as e:
        raise ToolError(str(e)) from e


@mcp.tool(annotations=READ_ONLY)
def abf_list_files(
    directory: Annotated[str, Field(description="Folder to search. ~ is expanded.")],
    recursive: Annotated[bool, Field(description="Also search subfolders.")] = False,
    limit: Annotated[int, Field(description="Maximum files to return (1-1000).")] = 200,
) -> dict[str, Any]:
    """List .abf recordings in a folder, sorted by path, with size and modification time."""
    return _guard(core.list_files, directory, recursive, limit)


@mcp.tool(annotations=READ_ONLY)
def abf_info(path: Path_) -> dict[str, Any]:
    """Summarise an ABF file: protocol, recording date, sample rate, sweep count and length,
    input channels with units, command (DAC) outputs, and tags/comments. Call this before
    plotting to choose sweeps, channels and time windows."""
    return _guard(core.info, path)


@mcp.tool(annotations=PLOT, structured_output=False)
def abf_plot_sweeps(
    path: Path_,
    sweeps: Annotated[list[int] | None, Field(
        description="0-based sweep numbers to plot. Omit for all sweeps (max 200).")] = None,
    channel: Annotated[int, Field(description="0-based input channel.")] = 0,
    mode: Annotated[core.PlotMode, Field(description=(
        "overlay: sweeps on top of each other (sweep-relative time). "
        "stacked: like overlay but each sweep shifted up by stack_offset. "
        "continuous: sweeps laid end to end on the recording's absolute time axis, with tags marked."
    ))] = "overlay",
    t_start: TStart = None,
    t_end: TEnd = None,
    baseline: Annotated[list[float] | None, Field(
        description="[start_sec, end_sec] window whose mean is subtracted from each sweep.",
        min_length=2, max_length=2)] = None,
    stack_offset: Annotated[float | None, Field(
        description="Vertical shift between sweeps in stacked mode, in channel units. Default: automatic.")] = None,
    show_command: Annotated[bool, Field(
        description="Add a lower panel with the command (stimulus) waveform.")] = False,
    show_tags: Annotated[bool, Field(description="Mark tags/comments in continuous mode.")] = True,
    title: Title = None,
    width: Width = 10,
    height: Annotated[float, Field(description="Figure height in inches (2-20).")] = 6,
    dpi: Dpi = 100,
    save_to: SaveTo = None,
    overwrite: Overwrite = False,
) -> list[Any]:
    """Plot one input channel across one or more sweeps of an ABF file and return a PNG.
    Use for comparing sweeps (e.g. a current-step family), viewing a whole gap-free or
    episodic recording, or zooming into a time window."""
    r = _guard(core.plot_sweeps, path, sweeps, channel, mode, t_start, t_end,
               tuple(baseline) if baseline else None, stack_offset, show_command, show_tags,
               title, width, height, dpi, save_to, overwrite)
    return [r.caption, Image(data=r.png, format="png")]


@mcp.tool(annotations=PLOT, structured_output=False)
def abf_plot_channels(
    path: Path_,
    sweep: Annotated[int, Field(description="0-based sweep number.")] = 0,
    channels: Annotated[list[int] | None, Field(
        description="0-based channels to plot, one panel each. Omit for all channels.")] = None,
    t_start: TStart = None,
    t_end: TEnd = None,
    show_command: Annotated[bool, Field(
        description="Add a bottom panel with the command (stimulus) waveform.")] = False,
    title: Title = None,
    width: Width = 10,
    height: Annotated[float | None, Field(
        description="Figure height in inches. Default scales with the number of panels.")] = None,
    dpi: Dpi = 100,
    save_to: SaveTo = None,
    overwrite: Overwrite = False,
) -> list[Any]:
    """Plot several input channels of a single sweep in stacked panels sharing a time axis,
    and return a PNG. Use to see e.g. voltage and current recorded together."""
    r = _guard(core.plot_channels, path, sweep, channels, t_start, t_end, show_command,
               title, width, height, dpi, save_to, overwrite)
    return [r.caption, Image(data=r.png, format="png")]


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
