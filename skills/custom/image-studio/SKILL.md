---
name: image-studio
description: Creates visually pleasing images - hero and banner images, blog and social graphics, illustrations, icons, backgrounds, posters, product and mood imagery - and finishes them for the web. Picks the right route (AI image model, code-drawn SVG, or the canvas-design / algorithmic-art / frontend-design skills), writes strong prompts, iterates by looking at the result, then crops, resizes and compresses. Use when the user asks for an image, picture, illustration, graphic, banner, hero image, thumbnail, icon set, background, or to edit or improve an existing image.
---

# Image studio

Your job is a good-looking image that fits where it will be used. Decide the route, make it, look at it, improve it, then finish it for its destination.

## 1. Brief (keep it short)

Settle these before making anything. Infer what you can from context (the website, earlier images, the brand) and only ask about what you can't:

- **Where it goes and its size**: hero banner (16:9, 1920 px wide), blog featured image (1200x630 for social cards), square social post (1:1), icon (SVG or 512 px), print.
- **What it must say**: one subject, one mood. "Warm, calm, local bakery at dawn" beats a list of ten things.
- **Look**: photo, flat illustration, line art, 3D, watercolour, abstract. Match existing images on the site.
- **Palette and type**: brand colours if any. Does the image need text? Prefer adding text in HTML/CSS over baking it into the image.

## 2. Pick the route

| Need | Route |
|---|---|
| Photo-like, painterly, rich scenes, people, food, places | AI model: `scripts/generate.py` (needs `OPENAI_API_KEY` or `GEMINI_API_KEY`) |
| Edit an existing photo (change sky, remove object, extend background) | AI model with `--edit input.png` |
| Icons, logos-in-progress, simple flat illustrations, patterns, diagrams, charts | Write SVG by hand. Exact, tiny, scalable, editable |
| Poster, art print, typographic composition | `canvas-design` skill |
| Generative / abstract art, flow fields, particles, textures | `algorithmic-art` skill |
| A whole page or UI that must look designed | `frontend-design` skill (and `theme-factory` for a ready palette + font pair) |
| Hand-drawn, informal, wireframe | `sketch` skill |

No API key and the user wants photo-like output? Say so plainly, offer the code-drawn alternative, and tell them which key to set. In cloud sessions the key is a network secret for `api.openai.com` or `generativelanguage.googleapis.com`.

## 3. Make it

**AI route.** Write the prompt with [prompting.md](prompting.md). Generate 2-3 variants first (`--n 3`, `--quality medium`), compare, then do the final at full quality:

```bash
python3 <skill-dir>/scripts/generate.py "<prompt>" -o images/hero.png --aspect 16:9 --n 3 --quality medium
python3 <skill-dir>/scripts/finish.py sheet images/hero-*.png -o images/compare.png
python3 <skill-dir>/scripts/generate.py "<refined prompt>" -o images/hero-final.png --aspect 16:9 --quality high
```

To keep a series consistent, pass the chosen image back with `--edit` and describe only what changes.

**SVG route.** Use a `viewBox`, a palette of 3-5 colours defined once, simple geometry, consistent stroke widths and corner radii. Render to PNG to check it (Playwright, `rsvg-convert` or the `sketch` skill's renderer).

## 4. Look, then improve (always)

Open every result with the Read tool before showing it. Check:

- **Composition**: one clear focal point; room left for any overlaid headline (state where: "empty sky in the upper third").
- **Crop safety**: the subject survives the crops it will get (16:9 desktop, roughly 4:5 on phones).
- **Defects**: warped hands, gibberish text, extra limbs, melted objects, odd logos, watermarks. Regenerate or edit them away; never ship them.
- **Fit**: colours and style match the site; contrast leaves overlaid text readable.

Do at most 3-4 rounds. If it is still not right, show the best two and ask which way to go.

## 5. Finish for its destination

```bash
python3 <skill-dir>/scripts/finish.py web images/hero-final.png -o dist/hero --aspect 16:9 --widths 1920 1280 768 --format webp --max-kb 250
python3 <skill-dir>/scripts/finish.py web images/card.png -o dist/og-card --aspect 1200:630 --widths 1200 --format jpg
```

Defaults that work: WebP at quality ~80 for photos and illustrations, PNG for flat graphics with few colours or transparency, SVG for icons. Heroes under ~250 KB, inline images under ~150 KB. Write alt text (what the image shows and why it's there, under ~125 characters) and hand it over with the files.

## Rules

- Keep the `.json` sidecar that `generate.py` writes; it records prompt and model. Tell the user the image is AI-generated so they can label it if their site needs to.
- Don't generate real, identifiable people, other companies' logos or trademarks, or imitations of a named living artist's style. Don't pass off generated images as real photos of a real business, product or event.
- Don't upscale small images to fake resolution; regenerate at the right size instead.
- For WordPress uploads, hand the finished files to `wordpress-site`.
