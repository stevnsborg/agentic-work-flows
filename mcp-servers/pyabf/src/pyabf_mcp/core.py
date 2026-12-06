"""File access, metadata and plotting for ABF recordings.

Kept free of MCP types so it can be unit tested and reused directly. Errors
are raised as ``AbfError`` with a message written for the calling agent.
"""

from __future__ import annotations

import io
import os
import threading
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Literal, Sequence

import matplotlib

matplotlib.use("Agg")  # never open a window; the server is headless

import numpy as np
import pyabf
from matplotlib import colormaps
from matplotlib.figure import Figure

ROOTS_ENV = "PYABF_MCP_ROOTS"
MAX_SWEEPS = 200          # sweeps per plot
MAX_POINTS_PER_TRACE = 8000  # after min/max decimation
MAX_LIST = 1000
MAX_PIXELS = 4000         # per side of a rendered PNG
LEGEND_MAX = 12

PlotMode = Literal["overlay", "stacked", "continuous"]

# pyABF keeps per-file state (the "current sweep"), and the cache shares ABF
# objects between calls, so every read of sweep data holds this lock.
_lock = threading.RLock()


class AbfError(Exception):
    """An expected failure, with a message the agent can act on."""


# --------------------------------------------------------------------------- paths


def allowed_roots() -> list[Path] | None:
    """Directories the server may touch, from PYABF_MCP_ROOTS; None means no limit."""
    raw = os.environ.get(ROOTS_ENV, "").strip()
    if not raw:
        return None
    return [Path(p).expanduser().resolve() for p in raw.split(os.pathsep) if p.strip()]


def _check_root(p: Path) -> None:
    roots = allowed_roots()
    if roots is None:
        return
    if not any(p == r or r in p.parents for r in roots):
        shown = os.pathsep.join(str(r) for r in roots)
        raise AbfError(f"{p} is outside the allowed folders ({ROOTS_ENV}={shown}). "
                       "Use a path inside one of them.")


def resolve_abf(path: str) -> Path:
    p = Path(path).expanduser().resolve()
    _check_root(p)
    if p.suffix.lower() != ".abf":
        raise AbfError(f"{p} is not an .abf file. Use abf_list_files to find recordings.")
    if not p.is_file():
        raise AbfError(f"{p} does not exist. Use abf_list_files on its folder to see what is there.")
    return p


def resolve_dir(path: str) -> Path:
    p = Path(path).expanduser().resolve()
    _check_root(p)
    if not p.is_dir():
        raise AbfError(f"{p} is not a directory.")
    return p


def resolve_output(path: str, overwrite: bool) -> Path:
    p = Path(path).expanduser().resolve()
    _check_root(p)
    if p.suffix.lower() != ".png":
        raise AbfError(f"save_to must end in .png, got {p.name}.")
    if not p.parent.is_dir():
        raise AbfError(f"Folder {p.parent} does not exist; create it first or pick another save_to.")
    if p.exists() and not overwrite:
        raise AbfError(f"{p} already exists. Pass overwrite=true to replace it, or choose another name.")
    return p


# --------------------------------------------------------------------------- loading


@lru_cache(maxsize=4)
def _load_cached(path: str, mtime_ns: int, size: int) -> pyabf.ABF:
    return pyabf.ABF(path)


def load(path: str) -> pyabf.ABF:
    p = resolve_abf(path)
    st = p.stat()
    try:
        with _lock:
            return _load_cached(str(p), st.st_mtime_ns, st.st_size)
    except Exception as e:  # pyABF raises a variety of errors on bad files
        raise AbfError(f"pyABF could not read {p}: {type(e).__name__}: {e}") from e


def _clean(s: object) -> str:
    return str(s).replace("\x00", "").strip() if s is not None else ""


def list_files(directory: str, recursive: bool = False, limit: int = 200) -> dict:
    d = resolve_dir(directory)
    limit = max(1, min(limit, MAX_LIST))
    pattern = "**/*" if recursive else "*"
    found = sorted(f for f in d.glob(pattern) if f.is_file() and f.suffix.lower() == ".abf")
    files = []
    for f in found[:limit]:
        st = f.stat()
        files.append({
            "path": str(f),
            "size_kb": round(st.st_size / 1024, 1),
            "modified": datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
        })
    return {"directory": str(d), "count": len(found), "truncated": len(found) > limit, "files": files}


def info(path: str) -> dict:
    abf = load(path)
    with _lock:
        channels = [
            {"index": i, "name": _clean(abf.adcNames[i]) or f"ADC{i}", "units": _clean(abf.adcUnits[i])}
            for i in abf.channelList
        ]
        dacs = [
            {"index": i, "name": _clean(n), "units": _clean(u)}
            for i, (n, u) in enumerate(zip(getattr(abf, "dacNames", []), getattr(abf, "dacUnits", [])))
            if _clean(n) or _clean(u)
        ]
        tags = [
            {"time_sec": round(float(t), 4), "sweep": int(s), "comment": _clean(c)}
            for t, s, c in zip(abf.tagTimesSec, abf.tagSweeps, abf.tagComments)
        ]
        return {
            "path": str(resolve_abf(path)),
            "abf_id": abf.abfID,
            "abf_version": abf.abfVersionString,
            "recorded": _clean(getattr(abf, "abfDateTimeString", "")),
            "protocol": _clean(abf.protocol),
            "protocol_path": _clean(getattr(abf, "protocolPath", "")),
            "file_comment": _clean(getattr(abf, "abfFileComment", "")),
            "sample_rate_hz": int(abf.sampleRate),
            "sweep_count": int(abf.sweepCount),
            "sweep_length_sec": round(float(abf.sweepLengthSec), 6),
            "total_length_sec": round(float(abf.dataLengthSec), 6),
            "channels": channels,
            "dac_outputs": dacs,
            "tags": tags,
        }


# --------------------------------------------------------------------------- plotting


@dataclass
class Trace:
    sweep: int
    x: np.ndarray
    y: np.ndarray
    c: np.ndarray | None  # command waveform, None if absent


def decimate(x: np.ndarray, y: np.ndarray, max_points: int = MAX_POINTS_PER_TRACE) -> tuple[np.ndarray, np.ndarray]:
    """Min/max decimation: keeps spikes visible when there are more samples than pixels."""
    n = len(y)
    if n <= max_points:
        return x, y
    buckets = max_points // 2
    starts = np.linspace(0, n, buckets + 1, dtype=np.int64)[:-1]
    ends = np.append(starts[1:], n)
    ymin = np.minimum.reduceat(y, starts)
    ymax = np.maximum.reduceat(y, starts)
    xs = np.empty(2 * buckets, dtype=x.dtype)
    ys = np.empty(2 * buckets, dtype=y.dtype)
    xs[0::2] = x[starts]
    xs[1::2] = x[(starts + ends - 1) // 2]
    ys[0::2] = ymin
    ys[1::2] = ymax
    return xs, ys


def _sweep_list(abf: pyabf.ABF, sweeps: Sequence[int] | None) -> list[int]:
    if sweeps is None or len(sweeps) == 0:
        sweeps = list(abf.sweepList)
    bad = [s for s in sweeps if not 0 <= s < abf.sweepCount]
    if bad:
        raise AbfError(f"Sweep(s) {bad} out of range; this file has sweeps 0..{abf.sweepCount - 1}.")
    if len(sweeps) > MAX_SWEEPS:
        raise AbfError(f"{len(sweeps)} sweeps requested; at most {MAX_SWEEPS} per plot. "
                       "Pass a subset in `sweeps`.")
    return list(dict.fromkeys(sweeps))


def _check_channel(abf: pyabf.ABF, channel: int) -> None:
    if not 0 <= channel < abf.channelCount:
        raise AbfError(f"Channel {channel} out of range; this file has channels 0..{abf.channelCount - 1}.")


def _window(x: np.ndarray, t_start: float | None, t_end: float | None) -> np.ndarray:
    mask = np.ones(len(x), dtype=bool)
    if t_start is not None:
        mask &= x >= t_start
    if t_end is not None:
        mask &= x <= t_end
    return mask


def _traces(abf, sweeps, channel, absolute, t_start, t_end, baseline) -> list[Trace]:
    out = []
    for s in sweeps:
        abf.setSweep(s, channel=channel, absoluteTime=absolute,
                     baseline=list(baseline) if baseline else [None, None])
        x, y = abf.sweepX.copy(), abf.sweepY.copy()
        c = abf.sweepC.copy() if hasattr(abf, "sweepC") else None
        if c is not None and (len(c) != len(x) or np.all(np.isnan(c))):
            c = None
        m = _window(x, t_start, t_end)
        if not m.any():
            raise AbfError(f"No samples in t_start={t_start}..t_end={t_end} for sweep {s} "
                           f"(sweep spans {x[0]:.4f}..{x[-1]:.4f} s).")
        out.append(Trace(s, x[m], y[m], c[m] if c is not None else None))
    return out


def _figure(width: float, height: float, dpi: int) -> Figure:
    width = min(max(width, 3.0), 20.0)
    height = min(max(height, 2.0), 20.0)
    dpi = min(max(dpi, 50), 300)
    if max(width, height) * dpi > MAX_PIXELS:
        dpi = int(MAX_PIXELS / max(width, height))
    return Figure(figsize=(width, height), dpi=dpi, layout="constrained")


def _render(fig: Figure, save_to: str | None, overwrite: bool) -> tuple[bytes, str | None]:
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    png = buf.getvalue()
    saved = None
    if save_to:
        out = resolve_output(save_to, overwrite)
        out.write_bytes(png)
        saved = str(out)
    return png, saved


def _label(abf: pyabf.ABF, channel: int) -> str:
    name = _clean(abf.adcNames[channel]) or f"ADC{channel}"
    return f"{name} ({_clean(abf.adcUnits[channel])})"


def _command_label(abf: pyabf.ABF, channel: int) -> str:
    try:
        return f"Command ({_clean(abf.dacUnits[channel])})"
    except (AttributeError, IndexError):
        return "Command"


@dataclass
class PlotResult:
    png: bytes
    caption: str
    saved_to: str | None


def plot_sweeps(
    path: str,
    sweeps: Sequence[int] | None = None,
    channel: int = 0,
    mode: PlotMode = "overlay",
    t_start: float | None = None,
    t_end: float | None = None,
    baseline: tuple[float, float] | None = None,
    stack_offset: float | None = None,
    show_command: bool = False,
    show_tags: bool = True,
    title: str | None = None,
    width: float = 10,
    height: float = 6,
    dpi: int = 100,
    save_to: str | None = None,
    overwrite: bool = False,
) -> PlotResult:
    if mode not in ("overlay", "stacked", "continuous"):
        raise AbfError(f"mode must be overlay, stacked or continuous, got {mode!r}.")
    if baseline is not None and (len(baseline) != 2 or baseline[0] >= baseline[1]):
        raise AbfError("baseline must be [start_sec, end_sec] with start < end (sweep-relative time).")
    abf = load(path)
    with _lock:
        _check_channel(abf, channel)
        sweeps = _sweep_list(abf, sweeps)
        traces = _traces(abf, sweeps, channel, mode == "continuous", t_start, t_end, baseline)

        has_cmd = show_command and any(t.c is not None for t in traces)
        fig = _figure(width, height, dpi)
        if has_cmd:
            ax, axc = fig.subplots(2, 1, sharex=True, height_ratios=[3, 1])
        else:
            ax, axc = fig.subplots(1, 1), None

        offset = 0.0
        if mode == "stacked":
            if stack_offset is None:
                spans = [np.nanmax(t.y) - np.nanmin(t.y) for t in traces]
                stack_offset = float(np.nanmedian(spans)) * 1.1 or 1.0
            offset = stack_offset

        cmap = colormaps["viridis"]
        single_color = mode == "continuous" or len(traces) == 1
        for i, t in enumerate(traces):
            color = "C0" if single_color else cmap(i / max(len(traces) - 1, 1))
            x, y = decimate(t.x, t.y)
            ax.plot(x, y + i * offset, lw=0.7, color=color, label=f"sweep {t.sweep}")
            if axc is not None and t.c is not None:
                xc, yc = decimate(t.x, t.c)
                axc.plot(xc, yc, lw=0.7, color=color)

        tags_drawn = 0
        if show_tags and mode == "continuous" and len(abf.tagTimesSec):
            lo, hi = traces[0].x[0], traces[-1].x[-1]
            for tt, comment in zip(abf.tagTimesSec, abf.tagComments):
                if lo <= tt <= hi:
                    ax.axvline(tt, color="crimson", lw=0.8, ls="--")
                    ax.annotate(_clean(comment), (tt, 1), xycoords=("data", "axes fraction"),
                                rotation=90, va="top", ha="right", fontsize=7, color="crimson")
                    tags_drawn += 1

        xlabel = "Time (s)" if mode != "continuous" else "Time since start of recording (s)"
        ylabel = _label(abf, channel)
        if baseline:
            ylabel = "Δ " + ylabel
        if mode == "stacked":
            ylabel += f", sweeps offset by {offset:.3g}"
        ax.set_ylabel(ylabel)
        (axc or ax).set_xlabel(xlabel)
        if axc is not None:
            axc.set_ylabel(_command_label(abf, channel))
        if not single_color and len(traces) <= LEGEND_MAX:
            ax.legend(fontsize=7, loc="best", frameon=False)
        ax.set_title(title or f"{abf.abfID}  ·  {_clean(abf.protocol) or 'no protocol'}", fontsize=10)
        ax.grid(alpha=0.25)

        png, saved = _render(fig, save_to, overwrite)

    parts = [f"{abf.abfID}: {mode} plot of {len(traces)} sweep(s) "
             f"{_ranges(sweeps)} on channel {channel} [{ylabel}]"]
    if t_start is not None or t_end is not None:
        parts.append(f"window {t_start if t_start is not None else 'start'}..{t_end if t_end is not None else 'end'} s")
    if baseline:
        parts.append(f"baseline-subtracted using {baseline[0]}..{baseline[1]} s")
    if show_command and not has_cmd:
        parts.append("no command waveform in this file")
    if tags_drawn:
        parts.append(f"{tags_drawn} tag(s) marked")
    if not single_color and len(traces) > LEGEND_MAX:
        parts.append("colour runs from first (purple) to last (yellow) sweep")
    if saved:
        parts.append(f"saved to {saved}")
    return PlotResult(png, "; ".join(parts) + ".", saved)


def plot_channels(
    path: str,
    sweep: int = 0,
    channels: Sequence[int] | None = None,
    t_start: float | None = None,
    t_end: float | None = None,
    show_command: bool = False,
    title: str | None = None,
    width: float = 10,
    height: float | None = None,
    dpi: int = 100,
    save_to: str | None = None,
    overwrite: bool = False,
) -> PlotResult:
    abf = load(path)
    with _lock:
        chans = list(channels) if channels else list(abf.channelList)
        for ch in chans:
            _check_channel(abf, ch)
        _sweep_list(abf, [sweep])
        rows = []
        for ch in chans:
            (t,) = _traces(abf, [sweep], ch, False, t_start, t_end, None)
            rows.append((ch, t))
        cmd = next((t.c for _, t in rows if t.c is not None), None) if show_command else None
        n = len(rows) + (1 if cmd is not None else 0)
        fig = _figure(width, height or min(2.2 * n + 0.8, 20), dpi)
        axes = np.atleast_1d(fig.subplots(n, 1, sharex=True))
        for ax, (ch, t) in zip(axes, rows):
            ax.plot(*decimate(t.x, t.y), lw=0.7, color=f"C{ch % 10}")
            ax.set_ylabel(_label(abf, ch), fontsize=8)
            ax.grid(alpha=0.25)
        if cmd is not None:
            axes[-1].plot(*decimate(rows[0][1].x, cmd), lw=0.7, color="black")
            axes[-1].set_ylabel(_command_label(abf, 0), fontsize=8)
            axes[-1].grid(alpha=0.25)
        axes[-1].set_xlabel("Time (s)")
        axes[0].set_title(title or f"{abf.abfID}  ·  sweep {sweep}", fontsize=10)
        png, saved = _render(fig, save_to, overwrite)

    caption = f"{abf.abfID}: sweep {sweep}, channels {chans} in {len(rows)} panel(s)"
    if show_command and cmd is None:
        caption += "; no command waveform in this file"
    if saved:
        caption += f"; saved to {saved}"
    return PlotResult(png, caption + ".", saved)


def _ranges(nums: Sequence[int]) -> str:
    """[0,1,2,5,7,8] -> '0-2, 5, 7-8'"""
    out, start, prev = [], None, None
    for n in list(nums) + [None]:
        if start is None:
            start = prev = n
        elif n is not None and n == prev + 1:
            prev = n
        else:
            out.append(f"{start}" if start == prev else f"{start}-{prev}")
            start = prev = n
    return "(" + ", ".join(out) + ")"
