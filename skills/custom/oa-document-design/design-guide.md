# House design guide

The association's documents share one design. pyABF's base template and stylesheet define it, and `design/style.toml` adjusts it. This guide says what is fixed, what can be changed, and how to check a result.

## What every document has

1. **Letterhead:** logo (optional) and the association's name in the primary colour, tagline below. Address, CVR and contact details right-aligned in small grey text. A primary-coloured rule underneath.
2. **Title (H1)** in the primary colour, then a **facts box** (time, place, attendance, or what/when/where) or a **recipient/meta block** (letters, invoices).
3. **Body** with H2 sections and a thin rule under each H2. Tables have small uppercase grey headers, a primary-coloured header line and light row lines. Amounts are right-aligned.
4. **Emphasis boxes:** decisions (minutes) and the price line (sales notice) sit in an accent-coloured box with a left border. Use them for those things only.
5. **Footer on every page:** name · address · CVR · `footer_text` on the left, "Side x af y" on the right.

Typography: one font family (default Inter, falling back to Helvetica/Arial/DejaVu Sans), 10.5 pt body, 21 pt title, 13 pt sections. A4 with 20 mm margins.

## What to change, and where

| Want | Change |
|---|---|
| Name, address, CVR, contact, bank | `design/style.toml` |
| Logo | Put the PNG/SVG in `design/`, set `logo = "logo.png"` |
| Colours | `primary_color`, `accent_color` (hex). Keep the primary dark enough for white paper (contrast ≥ 4.5:1 with white) |
| Font | `font_family` / `heading_font_family`. The font must be installed where the PDF is made |
| English documents | `language = "en"`, or a second style file `design/style-en.toml` |
| One fixed word | `[labels]` table, e.g. `board = "Bestyrelsen for A/B X"` |
| Spacing, sizes, anything visual | `design/extra.css` with `extra_css = "extra.css"`. Override classes from the base CSS: `.letterhead`, `.facts`, `.decision`, `.highlight`, `.totals`, `.doc-head`, `.signatures`, `h1`–`h3`, `table` |
| A section in a kind's structure | Copy the built-in template (`python3 -c "import pyabf.documents.render as r; print(r.TEMPLATE_DIR)"`) to `design/templates/<kind>.md.j2`, set `template_dir = "templates"`, then edit |

Rules:
- Changes go in the style folder, so they apply to every future document. Don't edit the CSS or HTML of a single output.
- Keep templates producing readable Markdown. The `.md` file is a real deliverable, readable in email, GitHub or any editor, not only a step towards the PDF.
- After a design change, render one document of each kind you use and check them (below) before using the change for real documents.

## Visual check (new design, long document, or anything unusual)

```bash
pyabf-doc pdf outbox/<file>.md --style design/style.toml --html
pdftoppm -r 60 -png outbox/<file>.pdf /tmp/preview   # one PNG per page
```

Look at the PNGs (or open the HTML) and check:

- [ ] Letterhead complete: name, address, CVR. No stray `None` or empty separators.
- [ ] Title and facts/meta block right. Dates written out in the document's language.
- [ ] Tables fit the width. Amounts right-aligned and in the same format (`1.234,50 kr.`).
- [ ] No heading alone at the bottom of a page, no table row split across pages, no empty last page.
- [ ] Footer on every page with the right page count.
- [ ] Nothing left in `[[...]]` unless the user knows about it.
- [ ] Colours: decision and price boxes in the accent colour, everything else neutral.
