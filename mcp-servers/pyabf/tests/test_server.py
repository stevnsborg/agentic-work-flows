"""End-to-end tests: synthetic ABF files, called through an in-process MCP client."""

from __future__ import annotations

import base64

import numpy as np
import pytest
from mcp import Client
from pyabf import abfWriter

from pyabf_mcp import core
from pyabf_mcp.server import mcp

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
SWEEPS, SAMPLES, RATE = 5, 4000, 20000


@pytest.fixture
def abf_dir(tmp_path):
    rng = np.random.default_rng(0)
    t = np.arange(SAMPLES) / RATE
    data = np.array([np.sin(2 * np.pi * 50 * t) * (i + 1) + rng.normal(0, 0.1, SAMPLES)
                     for i in range(SWEEPS)], dtype=np.float32)
    abfWriter.writeABF1(data, str(tmp_path / "cell1.abf"), RATE, units="pA")
    (tmp_path / "sub").mkdir()
    abfWriter.writeABF1(data[:2], str(tmp_path / "sub" / "cell2.abf"), RATE, units="mV")
    (tmp_path / "notes.txt").write_text("not an abf")
    return tmp_path


async def call(name, args):
    async with Client(mcp) as client:
        return await client.call_tool(name, args)


def text_of(result):
    return "\n".join(c.text for c in result.content if c.type == "text")


def png_of(result):
    (img,) = [c for c in result.content if c.type == "image"]
    assert img.mime_type == "image/png"
    data = base64.b64decode(img.data)
    assert data.startswith(PNG_MAGIC)
    return data


@pytest.fixture
def anyio_backend():
    return "asyncio"


pytestmark = pytest.mark.anyio


async def test_lists_tools():
    async with Client(mcp) as client:
        names = {t.name for t in (await client.list_tools()).tools}
    assert names == {"abf_list_files", "abf_info", "abf_plot_sweeps", "abf_plot_channels"}


async def test_list_files(abf_dir):
    r = await call("abf_list_files", {"directory": str(abf_dir)})
    assert not r.is_error
    assert r.structured_content["count"] == 1
    r = await call("abf_list_files", {"directory": str(abf_dir), "recursive": True})
    assert r.structured_content["count"] == 2


async def test_info(abf_dir):
    r = await call("abf_info", {"path": str(abf_dir / "cell1.abf")})
    assert not r.is_error, text_of(r)
    s = r.structured_content
    assert s["sweep_count"] == SWEEPS
    assert s["sample_rate_hz"] == RATE
    assert s["channels"][0]["units"] == "pA"
    assert "\x00" not in s["channels"][0]["name"]


@pytest.mark.parametrize("mode", ["overlay", "stacked", "continuous"])
async def test_plot_sweeps_modes(abf_dir, mode):
    r = await call("abf_plot_sweeps", {"path": str(abf_dir / "cell1.abf"), "mode": mode})
    assert not r.is_error, text_of(r)
    png_of(r)
    assert f"{mode} plot of {SWEEPS} sweep(s) (0-4)" in text_of(r)


async def test_plot_sweeps_options(abf_dir, tmp_path):
    out = tmp_path / "plot.png"
    args = {"path": str(abf_dir / "cell1.abf"), "sweeps": [0, 2], "t_start": 0.05, "t_end": 0.1,
            "baseline": [0.0, 0.01], "show_command": True, "save_to": str(out)}
    r = await call("abf_plot_sweeps", args)
    assert not r.is_error, text_of(r)
    assert out.read_bytes() == png_of(r)
    caption = text_of(r)
    assert "baseline-subtracted" in caption and "no command waveform" in caption
    # refuses to overwrite unless asked
    r = await call("abf_plot_sweeps", args)
    assert r.is_error and "overwrite" in text_of(r)
    r = await call("abf_plot_sweeps", {**args, "overwrite": True})
    assert not r.is_error


async def test_plot_channels(abf_dir):
    r = await call("abf_plot_channels", {"path": str(abf_dir / "cell1.abf"), "sweep": 3})
    assert not r.is_error, text_of(r)
    png_of(r)


@pytest.mark.parametrize("args, message", [
    ({"sweeps": [99]}, "out of range"),
    ({"channel": 3}, "Channel 3 out of range"),
    ({"t_start": 5.0}, "No samples"),
    ({"save_to": "/tmp/x.jpg"}, "must end in .png"),
])
async def test_plot_errors(abf_dir, args, message):
    r = await call("abf_plot_sweeps", {"path": str(abf_dir / "cell1.abf"), **args})
    assert r.is_error
    assert message in text_of(r)


async def test_missing_and_wrong_files(abf_dir):
    r = await call("abf_info", {"path": str(abf_dir / "nope.abf")})
    assert r.is_error and "does not exist" in text_of(r)
    r = await call("abf_info", {"path": str(abf_dir / "notes.txt")})
    assert r.is_error and "not an .abf" in text_of(r)


async def test_allowed_roots(abf_dir, monkeypatch):
    monkeypatch.setenv(core.ROOTS_ENV, str(abf_dir / "sub"))
    r = await call("abf_info", {"path": str(abf_dir / "cell1.abf")})
    assert r.is_error and "outside the allowed folders" in text_of(r)
    r = await call("abf_info", {"path": str(abf_dir / "sub" / "cell2.abf")})
    assert not r.is_error


def test_decimate_keeps_extremes():
    x = np.arange(100_000, dtype=float)
    y = np.zeros_like(x)
    y[12_345] = 10.0
    y[67_890] = -7.0
    xd, yd = core.decimate(x, y, 1000)
    assert len(yd) == 1000
    assert yd.max() == 10.0 and yd.min() == -7.0
    assert np.all(np.diff(xd) >= 0)
