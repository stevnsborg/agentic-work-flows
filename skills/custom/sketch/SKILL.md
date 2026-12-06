---
name: sketch
description: Makes simple hand-drawn style sketches - website and app wireframes, flowcharts, box-and-arrow diagrams, concept doodles, storyboards and "napkin" drawings - as SVG, PNG or an editable Excalidraw file. Use when the user asks for a sketch, rough drawing, wireframe, mockup on paper, whiteboard-style diagram, doodle, or anything that should look informal and hand-drawn rather than polished.
---

# Sketch

Produce a quick, informal drawing that communicates one idea. Hand-drawn style signals "draft, open to change", which is the point: people react to the idea, not the pixels.

## Choose the route

| The user wants | Use |
|---|---|
| Wireframe, flowchart, boxes and arrows, simple layout | `scripts/sketch.py` with a JSON scene (below) |
| Something they will keep editing by hand | Same scene, output `.excalidraw`; they open it at excalidraw.com (File > Open) |
| A loose illustration or doodle (a house, a person, a plant) | Hand-write SVG `<path>` elements and put them in the scene as `path` elements, or write the SVG directly. Keep it to simple outlines |
| A real diagram that must stay exact (architecture of record, org chart) | Not this skill. Use Mermaid or clean SVG (`--clean`) |
| A polished illustration, poster or photo-like image | Not this skill. Use `image-studio` |

## Steps

1. **Pin down the one idea.** What should someone understand in five seconds? Cut everything else. If the request is vague, make a sensible first sketch and ask after, rather than asking up front.
2. **Lay out on a grid.** Plan coordinates on a 20 px grid, leave 40 px margins, line shapes up, keep gaps equal. Read left to right or top to bottom. 3-9 shapes is the sweet spot.
3. **Write the scene** as JSON (format in the script's docstring: `python3 scripts/sketch.py -h`). Start from `examples/flow.json` (flowchart) or `examples/wireframe.json` (web page).
4. **Render and look.** Run `python3 <skill-dir>/scripts/sketch.py scene.json -o sketch.png`, then open the PNG with the Read tool and check: nothing overlaps, labels fit inside shapes, arrows touch the shapes they connect, the eye goes where it should. Fix and re-render. Two rounds is normal.
5. **Deliver** the PNG (for viewing or pasting) plus the SVG or `.excalidraw` if they will edit it. Keep the scene JSON next to it so the sketch can be changed later.

## Style rules

- **Colour sparingly.** Mostly black on off-white (`#fffdf7`). Use fill colour only to group or highlight. A soft palette that works: blue `#a5d8ff`, green `#b2f2bb`, yellow `#ffec99`, orange `#ffd8a8`, red `#ffc9c9`, violet `#d0bfff`, grey `#dee2e6`.
- **Fill styles:** `hachure` (default, diagonal pencil lines) for most shapes, `solid` for the single thing that matters (a call-to-action button), `cross` rarely.
- **Text:** short labels, 2-4 words. Title 26-32 px, labels 18-20 px, notes 14-16 px in grey `#868e96`. Use `\n` for line breaks; the script does not wrap.
- **Wireframes:** an image placeholder is a grey box with an X through it (two `line` elements). Put real headings in, not lorem ipsum, when you know them.
- **Shapes:** rectangles for things/steps, diamonds for decisions, ellipses for start/end or people. Dashed arrows for optional or async paths.
- `roughness` 0.6-1.0 reads as neat hand-drawing; 1.5+ is deliberately scrappy. `--clean` gives straight lines with the same layout.

## Notes

- Text uses the bundled Patrick Hand font (SIL OFL, `fonts/OFL.txt`), embedded in the SVG so it looks the same everywhere. `--no-embed-font` makes a smaller SVG that falls back to system fonts.
- PNG output needs one renderer: `rsvg-convert`, `cairosvg`, Playwright (Python or Node) or ImageMagick. The script tries them in that order.
- `.excalidraw` output skips `path` elements and uses Excalidraw's own font and roughness, so it looks slightly different from the PNG.
- For WordPress, upload the PNG (most sites block SVG uploads). See `wordpress-site`.
