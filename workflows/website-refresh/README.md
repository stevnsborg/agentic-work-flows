# Workflow: website refresh

**Goal:** go from "this page should look better" to a reviewed, live change on a WordPress site, with a sketch, finished images and a backup for every edit.

**Trigger:** manually, e.g. "Refresh the About page on my site with a new hero image" or "Redesign the homepage sections".

## Building blocks

| Kind  | Name | Role in this workflow |
|-------|------|-----------------------|
| skill | `wordpress-site` | Read the live page, back up, dry-run, apply, restore |
| skill | `sketch` | Hand-drawn wireframe of the proposed layout to agree on before building |
| skill | `frontend-design` / `theme-factory` | Visual direction: palette, type pairing, section layout |
| skill | `image-studio` | Hero and section images: generate or draw, review, crop, compress, alt text |
| skill | `canvas-design` / `algorithmic-art` | Posters, patterns and abstract backgrounds when a photo isn't right |
| skill | `humanizer` | Make the new copy read naturally |
| skill (optional, GPL, install separately) | `wp-block-themes`, `wp-patterns` | Theme-level changes (theme.json, templates, patterns) |

## Steps

1. **Connect and read.** `wp_rest.py check`, then find the page and save its current markup (`get ... --raw content`). Screenshot the live page at desktop and mobile widths.
2. **Agree the direction.** Sketch the proposed layout with `sketch` (start from `examples/wireframe.json`). Note the palette and fonts the site already uses. Show the sketch and get a yes before making anything polished.
3. **Make the images.** With `image-studio`: 2-3 variants, contact sheet, pick one, final at high quality, then `finish.py web` to the sizes the theme uses. Write alt text.
4. **Write the content.** Edit the block markup locally: copy existing blocks and change them; keep the theme's own blocks and classes. Run new copy through `humanizer`.
5. **Upload and stage.** Upload images (`upload --apply`). For big changes, create a **draft copy** of the page (`create pages --status draft`) and share the preview link instead of editing the live page.
6. **Apply.** After the user approves, `update ... --apply` on the live page (backup is automatic). Verify the public page at desktop and mobile widths.
7. **Hand over.** Before/after screenshots, the list of changed items with links, uploaded media ids, and the backup paths with the restore command.

## Inputs / outputs

- **Inputs:** site URL, an Application Password (as env vars), what should change, any brand colours, fonts or photos.
- **Outputs:** the updated page, new media in the library, `wp-backups/<host>/*.json`, the sketch and image source files (with the prompt sidecars).

## Guardrails

- Drafts first; publish only on request. Ask before menu, settings, style or theme changes.
- One page at a time unless the user asks for a batch.
- No real people's likenesses or other companies' logos in generated images.
