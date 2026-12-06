#!/usr/bin/env python3
"""Turn a small JSON scene into a hand-drawn sketch: SVG, PNG or an .excalidraw file.

Usage:
    python3 sketch.py scene.json -o out.svg             # sketchy SVG
    python3 sketch.py scene.json -o out.png             # SVG rendered to PNG (needs a renderer, see below)
    python3 sketch.py scene.json -o out.excalidraw      # editable file for excalidraw.com
    python3 sketch.py scene.json -o out.svg --clean     # straight lines, no wobble

Scene format (all coordinates in px, origin top-left):

    {
      "width": 800, "height": 500,
      "background": "#fffdf7",          # optional; "none" for transparent
      "seed": 7,                        # optional; same seed -> same wobble
      "roughness": 1.0,                 # optional; 0 = clean, 2 = very loose
      "font": "hand",                   # optional; "hand" | "sans" | "mono" | any CSS font-family
      "elements": [
        {"type": "rect",    "x": 40, "y": 40, "w": 200, "h": 120, "fill": "#a5d8ff", "label": "Client"},
        {"type": "ellipse", "x": 400, "y": 60, "w": 160, "h": 100, "fill": "#ffd8a8", "fill_style": "hachure"},
        {"type": "diamond", "x": 300, "y": 250, "w": 140, "h": 100, "label": "ok?"},
        {"type": "line",    "points": [[40, 300], [200, 320], [260, 400]]},
        {"type": "arrow",   "from": [240, 100], "to": [400, 110], "label": "HTTPS"},
        {"type": "text",    "x": 40, "y": 470, "text": "Figure 1", "size": 18, "align": "left"},
        {"type": "path",    "d": "M 600 300 C 650 250, 700 350, 750 300"}
      ]
    }

Common element keys: stroke (default "#1e1e1e"), stroke_width (2), fill (none),
fill_style ("hachure" | "solid" | "cross", default "hachure"), dashed (false),
label (centred text for rect/ellipse/diamond, midpoint text for arrow/line),
size (font size, 20), color (text colour), id (unused, for your own reference).

PNG rendering tries, in order: rsvg-convert, cairosvg (Python), Playwright (Python, then Node),
ImageMagick. Install any one of them.
"""

import argparse
import json
import math
import random
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from xml.sax.saxutils import escape

FONTS = {
    "hand": "'Patrick Hand', 'Virgil', 'Excalifont', 'Comic Neue', 'Segoe Print', 'Comic Sans MS', cursive",
    "sans": "'Inter', 'Helvetica Neue', Arial, sans-serif",
    "mono": "'JetBrains Mono', 'Fira Code', Menlo, monospace",
}
EXCALIDRAW_FONT = {"hand": 1, "sans": 2, "mono": 3}
HAND_FONT = Path(__file__).resolve().parent.parent / "fonts" / "PatrickHand-Regular.ttf"


class Rough:
    """Minimal rough.js-style line jitter. Every stroke is drawn twice with small offsets."""

    def __init__(self, seed, roughness):
        self.rng = random.Random(seed)
        self.r = roughness

    def j(self, amount):
        return self.rng.uniform(-amount, amount) * self.r

    def line(self, x1, y1, x2, y2):
        """One wobbly stroke as a cubic bezier path segment string (starting with M)."""
        length = math.hypot(x2 - x1, y2 - y1)
        off = min(length * 0.03, 3.0) + 0.5
        bow = min(length * 0.02, 4.0)
        # Perpendicular unit vector for a slight bow.
        nx, ny = ((y1 - y2) / length, (x2 - x1) / length) if length else (0, 0)
        b1, b2 = self.j(bow), self.j(bow)
        c1 = (x1 + (x2 - x1) * 0.33 + nx * b1 + self.j(off), y1 + (y2 - y1) * 0.33 + ny * b1 + self.j(off))
        c2 = (x1 + (x2 - x1) * 0.66 + nx * b2 + self.j(off), y1 + (y2 - y1) * 0.66 + ny * b2 + self.j(off))
        s = (x1 + self.j(off), y1 + self.j(off))
        e = (x2 + self.j(off), y2 + self.j(off))
        return f"M{s[0]:.1f} {s[1]:.1f} C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {e[0]:.1f} {e[1]:.1f}"

    def double_line(self, x1, y1, x2, y2):
        if self.r == 0:
            return f"M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}"
        return self.line(x1, y1, x2, y2) + " " + self.line(x1, y1, x2, y2)

    def polyline(self, pts, closed=False):
        if closed:
            pts = list(pts) + [pts[0]]
        return " ".join(self.double_line(*pts[i], *pts[i + 1]) for i in range(len(pts) - 1))

    def ellipse(self, cx, cy, rx, ry):
        if self.r == 0:
            return (f"M{cx - rx:.1f} {cy:.1f} A{rx:.1f} {ry:.1f} 0 1 0 {cx + rx:.1f} {cy:.1f} "
                    f"A{rx:.1f} {ry:.1f} 0 1 0 {cx - rx:.1f} {cy:.1f}")
        out = []
        for _ in range(2):
            n = 18
            start = self.rng.uniform(0, 2 * math.pi)
            # Overshoot a little past a full turn, like a quick hand-drawn loop.
            pts = []
            for i in range(n + 3):
                a = start + 2 * math.pi * i / n
                k = 1 + self.j(0.04)
                pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
            out.append(catmull_rom(pts))
        return " ".join(out)


def catmull_rom(pts):
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d


def hachure(rough, poly, gap=8, angle=-41, cross=False):
    """Diagonal fill lines clipped to a convex-ish polygon (scanline intersection)."""
    lines = []
    for ang in ([angle, angle + 90] if cross else [angle]):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        # Rotate polygon so hachure lines become horizontal scanlines.
        rot = [(x * ca + y * sa, -x * sa + y * ca) for x, y in poly]
        ys = [p[1] for p in rot]
        y = min(ys) + gap / 2
        while y < max(ys):
            xs = []
            for i in range(len(rot)):
                (x1, y1), (x2, y2) = rot[i], rot[(i + 1) % len(rot)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa, xb = xs[k] + 2, xs[k + 1] - 2
                if xb > xa:
                    p = (xa * ca - y * sa, xa * sa + y * ca)
                    q = (xb * ca - y * sa, xb * sa + y * ca)
                    lines.append(rough.line(*p, *q) if rough.r else f"M{p[0]:.1f} {p[1]:.1f} L{q[0]:.1f} {q[1]:.1f}")
            y += gap
    return " ".join(lines)


def ellipse_poly(cx, cy, rx, ry, n=36):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def shape_poly(el):
    x, y, w, h = el["x"], el["y"], el["w"], el["h"]
    t = el["type"]
    if t == "rect":
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    if t == "diamond":
        return [(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)]
    return ellipse_poly(x + w / 2, y + h / 2, w / 2, h / 2)


def text_svg(x, y, text, el, font, anchor="middle"):
    size = el.get("size", 20)
    color = el.get("color", el.get("stroke", "#1e1e1e"))
    lines = str(text).split("\n")
    first = y - (len(lines) - 1) * size * 0.6
    spans = "".join(
        f'<tspan x="{x:.1f}" y="{first + i * size * 1.2:.1f}">{escape(line)}</tspan>' for i, line in enumerate(lines)
    )
    return (f'<text font-family="{escape(font)}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" dominant-baseline="middle" style="white-space:pre">{spans}</text>')


def label_pos(pts, gap=16):
    """Midpoint of the middle segment, pushed sideways so the label doesn't sit on the line."""
    mid = len(pts) // 2
    (ax, ay), (bx, by) = pts[mid - 1], pts[mid]
    length = math.hypot(bx - ax, by - ay) or 1
    nx, ny = (ay - by) / length, (bx - ax) / length
    if ny > 0:  # prefer above / to the left
        nx, ny = -nx, -ny
    return (ax + bx) / 2 + nx * gap, (ay + by) / 2 + ny * gap


def arrowhead(rough, x1, y1, x2, y2, size=14):
    a = math.atan2(y2 - y1, x2 - x1)
    pts = []
    for s in (1, -1):
        pts.append((x2 - size * math.cos(a + s * 0.45), y2 - size * math.sin(a + s * 0.45)))
    return rough.double_line(*pts[0], x2, y2) + " " + rough.double_line(*pts[1], x2, y2)


def to_svg(scene, clean=False, embed_font=True):
    W, H = scene.get("width", 800), scene.get("height", 600)
    rough = Rough(scene.get("seed", 1), 0 if clean else scene.get("roughness", 1.0))
    font = FONTS.get(scene.get("font", "hand"), scene.get("font", "hand"))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    if embed_font and scene.get("font", "hand") == "hand" and HAND_FONT.is_file():
        import base64
        data = base64.b64encode(HAND_FONT.read_bytes()).decode()
        out.append(f"<style>@font-face{{font-family:'Patrick Hand';src:url(data:font/ttf;base64,{data}) format('truetype')}}</style>")
    bg = scene.get("background", "#ffffff")
    if bg and bg != "none":
        out.append(f'<rect width="100%" height="100%" fill="{bg}"/>')
    for el in scene["elements"]:
        t = el["type"]
        stroke = el.get("stroke", "#1e1e1e")
        sw = el.get("stroke_width", 2)
        dash = ' stroke-dasharray="8 6"' if el.get("dashed") else ""
        style = f'fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{dash}'
        if t in ("rect", "ellipse", "diamond"):
            poly = shape_poly(el)
            fill = el.get("fill")
            if fill and fill != "none":
                fs = el.get("fill_style", "hachure")
                if fs == "solid":
                    pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in poly)
                    out.append(f'<polygon points="{pts}" fill="{fill}" stroke="none"/>')
                else:
                    out.append(f'<path d="{hachure(rough, poly, cross=fs == "cross")}" fill="none" '
                               f'stroke="{fill}" stroke-width="{max(1, sw * 0.75)}" stroke-linecap="round"/>')
            if t == "ellipse":
                d = rough.ellipse(el["x"] + el["w"] / 2, el["y"] + el["h"] / 2, el["w"] / 2, el["h"] / 2)
            else:
                d = rough.polyline(poly, closed=True)
            out.append(f'<path d="{d}" {style}/>')
            if el.get("label"):
                out.append(text_svg(el["x"] + el["w"] / 2, el["y"] + el["h"] / 2, el["label"], el, font))
        elif t in ("line", "arrow"):
            pts = el.get("points") or [el["from"], el["to"]]
            d = rough.polyline([tuple(p) for p in pts])
            if t == "arrow":
                d += " " + arrowhead(rough, *pts[-2], *pts[-1])
                if el.get("both"):
                    d += " " + arrowhead(rough, *pts[1], *pts[0])
            out.append(f'<path d="{d}" {style}/>')
            if el.get("label"):
                lx, ly = label_pos(pts)
                lab = dict(el, size=el.get("size", 16))
                out.append(text_svg(lx, ly, el["label"], lab, font))
        elif t == "path":
            out.append(f'<path d="{escape(el["d"])}" {style}/>')
        elif t == "text":
            anchor = {"left": "start", "center": "middle", "right": "end"}[el.get("align", "left")]
            out.append(text_svg(el["x"], el["y"], el["text"], el, font, anchor))
        else:
            sys.exit(f"error: unknown element type {t!r}")
    out.append("</svg>")
    return "\n".join(out)


def to_excalidraw(scene):
    """Map the scene onto Excalidraw elements so it can be opened and edited at excalidraw.com."""
    rng = random.Random(scene.get("seed", 1))
    now = int(time.time() * 1000)
    font = EXCALIDRAW_FONT.get(scene.get("font", "hand"), 1)
    roughness = 0 if scene.get("roughness", 1.0) == 0 else (2 if scene.get("roughness", 1.0) > 1.5 else 1)
    els = []

    def base(t, x, y, w, h, el):
        fill = el.get("fill", "transparent")
        return {
            "id": f"el{len(els)}_{rng.randrange(1 << 30)}", "type": t, "x": x, "y": y, "width": w, "height": h,
            "angle": 0, "strokeColor": el.get("stroke", "#1e1e1e"),
            "backgroundColor": "transparent" if fill in (None, "none") else fill,
            "fillStyle": {"solid": "solid", "cross": "cross-hatch"}.get(el.get("fill_style"), "hachure"),
            "strokeWidth": el.get("stroke_width", 2), "strokeStyle": "dashed" if el.get("dashed") else "solid",
            "roughness": roughness, "opacity": 100, "groupIds": [], "frameId": None, "roundness": None,
            "seed": rng.randrange(1 << 31), "version": 1, "versionNonce": rng.randrange(1 << 31),
            "isDeleted": False, "boundElements": [], "updated": now, "link": None, "locked": False,
        }

    def text(x, y, s, el, align="center", container=None):
        size = el.get("size", 20)
        lines = str(s).split("\n")
        w = max(len(line) for line in lines) * size * 0.55
        h = len(lines) * size * 1.25
        if align == "center":
            x -= w / 2
        elif align == "right":
            x -= w
        t = base("text", x, y - h / 2, w, h, {"stroke": el.get("color", el.get("stroke", "#1e1e1e"))})
        t.update({"text": str(s), "originalText": str(s), "fontSize": size, "fontFamily": font,
                  "textAlign": align, "verticalAlign": "middle", "containerId": container,
                  "lineHeight": 1.25, "autoResize": True})
        return t

    for el in scene["elements"]:
        t = el["type"]
        if t in ("rect", "ellipse", "diamond"):
            shape = base({"rect": "rectangle"}.get(t, t), el["x"], el["y"], el["w"], el["h"], el)
            els.append(shape)
            if el.get("label"):
                lab = text(el["x"] + el["w"] / 2, el["y"] + el["h"] / 2, el["label"], el, container=shape["id"])
                shape["boundElements"].append({"type": "text", "id": lab["id"]})
                els.append(lab)
        elif t in ("line", "arrow"):
            pts = el.get("points") or [el["from"], el["to"]]
            x0, y0 = pts[0]
            xs, ys = [p[0] - x0 for p in pts], [p[1] - y0 for p in pts]
            ln = base(t, x0, y0, max(xs) - min(xs), max(ys) - min(ys), el)
            ln.update({"points": [[a, b] for a, b in zip(xs, ys)], "lastCommittedPoint": None,
                       "startBinding": None, "endBinding": None,
                       "startArrowhead": "arrow" if t == "arrow" and el.get("both") else None,
                       "endArrowhead": "arrow" if t == "arrow" else None})
            els.append(ln)
            if el.get("label"):
                lx, ly = label_pos(pts)
                els.append(text(lx, ly, el["label"], dict(el, size=el.get("size", 16))))
        elif t == "text":
            els.append(text(el["x"], el["y"], el["text"], el, align=el.get("align", "left")))
        elif t == "path":
            print("warning: 'path' elements are skipped in .excalidraw output", file=sys.stderr)
    bg = scene.get("background", "#ffffff")
    return {"type": "excalidraw", "version": 2, "source": "awf-sketch", "elements": els,
            "appState": {"viewBackgroundColor": "#ffffff" if bg == "none" else bg, "gridSize": None}, "files": {}}


def render_png(svg_path, png_path, scale):
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-z", str(scale), "-o", str(png_path), str(svg_path)], check=True)
        return "rsvg-convert"
    try:
        import cairosvg  # type: ignore
        cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), scale=scale)
        return "cairosvg"
    except ImportError:
        pass
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(device_scale_factor=scale)
            page.goto(Path(svg_path).resolve().as_uri())
            page.locator("svg").screenshot(path=str(png_path), omit_background=True)
            browser.close()
        return "playwright"
    except ImportError:
        pass
    if shutil.which("node"):
        js = (
            "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
            "const p=await b.newPage({deviceScaleFactor:+process.argv[3]});await p.goto(process.argv[1]);"
            "await p.locator('svg').screenshot({path:process.argv[2],omitBackground:true});await b.close();})()"
            ".catch(e=>{console.error(e.message);process.exit(1)})"
        )
        r = subprocess.run(["node", "-e", js, Path(svg_path).resolve().as_uri(), str(png_path), str(scale)],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return "playwright (node)"
    for tool in ("magick", "convert"):
        if shutil.which(tool):
            r = subprocess.run([tool, "-background", "none", "-density", str(96 * scale), str(svg_path), str(png_path)],
                               capture_output=True, text=True)
            if r.returncode == 0:
                return tool
    sys.exit("error: no SVG renderer found. Install one of: librsvg (rsvg-convert), cairosvg, playwright, ImageMagick")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", help="scene JSON file, or - for stdin")
    ap.add_argument("-o", "--out", required=True, help="output path: .svg, .png or .excalidraw")
    ap.add_argument("--clean", action="store_true", help="straight, clean lines (no hand-drawn wobble)")
    ap.add_argument("--no-embed-font", action="store_true",
                    help="don't embed the bundled handwriting font (smaller SVG; text falls back to system fonts)")
    ap.add_argument("--scale", type=float, default=2, help="PNG pixel scale (default 2)")
    args = ap.parse_args()

    scene = json.load(sys.stdin if args.scene == "-" else open(args.scene, encoding="utf-8"))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix == ".excalidraw":
        out.write_text(json.dumps(to_excalidraw(scene), indent=1), encoding="utf-8")
    elif out.suffix == ".svg":
        out.write_text(to_svg(scene, args.clean, not args.no_embed_font), encoding="utf-8")
    elif out.suffix == ".png":
        with tempfile.TemporaryDirectory() as tmp:
            svg = Path(tmp) / "scene.svg"
            svg.write_text(to_svg(scene, args.clean, not args.no_embed_font), encoding="utf-8")
            print(f"rendered with {render_png(svg, out, args.scale)}")
    else:
        sys.exit("error: output must end in .svg, .png or .excalidraw")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
