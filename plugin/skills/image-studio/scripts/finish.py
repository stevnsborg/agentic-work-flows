#!/usr/bin/env python3
"""Finish images for real use: crop to an aspect ratio, resize, export web formats, compare variants.

Needs Pillow (pip install pillow).

Usage:
    python3 finish.py web hero.png -o out/hero --aspect 16:9 --widths 1920 1280 768 --format webp
        -> out/hero-1920.webp, out/hero-1280.webp, out/hero-768.webp (EXIF stripped, sRGB, optimised)
    python3 finish.py web logo.png -o out/logo --widths 512 --format png
    python3 finish.py web photo.jpg -o out/photo --max-kb 200 --format jpg
    python3 finish.py sheet a.png b.png c.png -o compare.png         # labelled side-by-side contact sheet
    python3 finish.py info hero.png                                  # size, mode, file size, mean colours

Cropping keeps the centre unless --focus is given as "x,y" in 0..1 (e.g. 0.5,0.3 keeps the upper middle).
"""

import argparse
import io
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageOps
except ImportError:
    sys.exit("error: Pillow is required: pip install pillow")


def crop_aspect(img, aspect, focus):
    w, h = img.size
    aw, ah = (float(v) for v in aspect.split(":"))
    target = aw / ah
    fx, fy = focus
    if w / h > target:  # too wide
        nw = round(h * target)
        left = min(max(round(fx * w - nw / 2), 0), w - nw)
        return img.crop((left, 0, left + nw, h))
    nh = round(w / target)
    top = min(max(round(fy * h - nh / 2), 0), h - nh)
    return img.crop((0, top, w, top + nh))


def encode(img, fmt, quality):
    buf = io.BytesIO()
    if fmt in ("jpg", "jpeg"):
        img.convert("RGB").save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    elif fmt == "webp":
        img.save(buf, "WEBP", quality=quality, method=6)
    elif fmt == "avif":
        img.save(buf, "AVIF", quality=quality)
    else:
        img.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def cmd_web(a):
    img = ImageOps.exif_transpose(Image.open(a.image))
    img = img.convert("RGBA" if img.mode in ("RGBA", "LA", "P") and a.format in ("png", "webp", "avif") else "RGB")
    if a.aspect:
        img = crop_aspect(img, a.aspect, tuple(float(v) for v in a.focus.split(",")))
    widths = a.widths or [img.width]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    for w in widths:
        if w > img.width:
            print(f"skip {w}px: source is only {img.width}px wide (would upscale)")
            continue
        im = img.resize((w, round(img.height * w / img.width)), Image.LANCZOS) if w != img.width else img
        q = a.quality
        data = encode(im, a.format, q)
        while a.max_kb and len(data) > a.max_kb * 1024 and a.format != "png" and q > 40:
            q -= 5
            data = encode(im, a.format, q)
        ext = "jpg" if a.format == "jpeg" else a.format
        path = out.with_name(f"{out.name}-{w}.{ext}") if len(widths) > 1 else out.with_suffix(f".{ext}")
        path.write_bytes(data)
        note = f" (quality {q})" if a.format != "png" else ""
        print(f"wrote {path}  {im.width}x{im.height}  {len(data) // 1024} KB{note}")


def cmd_sheet(a):
    thumbs = []
    for p in a.images:
        im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        im.thumbnail((a.cell, a.cell))
        thumbs.append((Path(p).name, im))
    cols = min(a.cols, len(thumbs))
    rows = -(-len(thumbs) // cols)
    pad, label = 16, 28
    W = cols * (a.cell + pad) + pad
    H = rows * (a.cell + pad + label) + pad
    sheet = Image.new("RGB", (W, H), "#f1f3f5")
    d = ImageDraw.Draw(sheet)
    for i, (name, im) in enumerate(thumbs):
        x = pad + (i % cols) * (a.cell + pad)
        y = pad + (i // cols) * (a.cell + pad + label)
        sheet.paste(im, (x + (a.cell - im.width) // 2, y + (a.cell - im.height) // 2))
        d.text((x, y + a.cell + 6), f"{i + 1}. {name}", fill="#212529")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out)
    print(f"wrote {a.out}")


def cmd_info(a):
    for p in a.images:
        im = Image.open(p)
        small = im.convert("RGB").resize((64, 64))
        colours = sorted(small.getcolors(64 * 64), reverse=True)[:5]
        hexes = ", ".join("#%02x%02x%02x" % c for _, c in colours)
        print(f"{p}: {im.width}x{im.height} {im.mode} {im.format} {Path(p).stat().st_size // 1024} KB; top colours {hexes}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("web", help="crop/resize/export for the web")
    w.add_argument("image")
    w.add_argument("-o", "--out", required=True, help="output path without extension")
    w.add_argument("--aspect", help="crop to this ratio first, e.g. 16:9")
    w.add_argument("--focus", default="0.5,0.5", help="crop focus point x,y in 0..1")
    w.add_argument("--widths", type=int, nargs="+", help="one output per width (no upscaling)")
    w.add_argument("--format", default="webp", choices=["webp", "jpg", "jpeg", "png", "avif"])
    w.add_argument("--quality", type=int, default=82)
    w.add_argument("--max-kb", type=int, help="lower quality until each file is under this size")
    s = sub.add_parser("sheet", help="contact sheet to compare variants")
    s.add_argument("images", nargs="+")
    s.add_argument("-o", "--out", required=True)
    s.add_argument("--cell", type=int, default=360)
    s.add_argument("--cols", type=int, default=3)
    i = sub.add_parser("info", help="dimensions, size and dominant colours")
    i.add_argument("images", nargs="+")
    a = ap.parse_args()
    {"web": cmd_web, "sheet": cmd_sheet, "info": cmd_info}[a.cmd](a)


if __name__ == "__main__":
    main()
