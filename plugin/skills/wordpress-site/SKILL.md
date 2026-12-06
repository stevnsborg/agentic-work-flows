---
name: wordpress-site
description: Safely changes a live WordPress website - edit page and post content (block markup), create drafts, upload and attach images, update menus, site title, settings and global styles (theme.json) - through the REST API with an Application Password, or with WP-CLI when there is shell access. Backs up before every change, dry-runs by default and can restore. Use when the user wants to update, fix, redesign or add content to their WordPress site, upload images to it, or asks "change X on my website".
---

# WordPress site

You are editing someone's live website. Visitors see mistakes immediately, so: read first, back up, show the change, apply only what was asked, and verify.

## Setup (once per site)

1. The user creates an **Application Password**: WP Admin > Users > Profile > Application Passwords > name it "Claude" > Add. It needs a role that can do the job (Editor for content, Administrator for menus, settings and styles). Application Passwords need HTTPS.
2. Provide credentials as environment variables, never in chat or in git:
   ```
   WP_URL=https://example.com
   WP_USER=their-username
   WP_APP_PASSWORD=xxxx xxxx xxxx xxxx xxxx xxxx
   ```
   Locally: a `wp-site.env` file (add it to `.gitignore`) passed with `--env-file`. In a cloud session: environment variables or a network secret for the site's host, and the host must be allowed by the environment's network policy.
3. Run `python3 <skill-dir>/scripts/wp_rest.py check`. It confirms the login, shows the role and what it can do, and lists REST namespaces (e.g. `wc/v3` means WooCommerce is installed).

If REST returns 401/403 even with correct credentials, a security plugin or host firewall is usually blocking the REST API or Basic auth; tell the user which setting to look for rather than trying workarounds.

## The loop for every change

1. **Find** the object: `wp_rest.py list pages --search "about"`; check the slug and link with the user if there is any doubt.
2. **Read** it: `wp_rest.py get pages 42 --raw content > about.html`. Edit the raw block markup, not the rendered HTML.
3. **Dry run**: `wp_rest.py update pages 42 --content-file about.html`. Read the diff. Change only what was asked; keep every block comment (`<!-- wp:... -->`) balanced and valid.
4. **Apply**: add `--apply`. The script saves a backup to `wp-backups/<host>/` first.
5. **Verify**: fetch the public URL (or screenshot it with Playwright) and check it renders right, on mobile width too.
6. **Report** what changed with the link, and the backup path. To undo: `wp_rest.py restore <backup.json> --apply`.

## Defaults and limits

- New posts and pages are created as **drafts**. Publish only when the user says so (`--status publish`). Say when an item you are editing is already published, because the change goes live at once.
- Ask before: publishing, deleting or trashing anything, changing site-wide settings (title, permalinks, reading settings), menus, global styles, themes or plugins, or editing more than a handful of items in one go.
- Never install, activate or update plugins/themes, change users or roles, or touch `wp-config.php` without an explicit request. For those, WP-CLI or the admin UI is the right tool, and a full backup (host snapshot or `wp db export`) should come first.
- Images: make and compress them first (`image-studio`, `finish.py web`), upload with alt text (`wp_rest.py upload hero.webp --alt "..." --apply`), then use the returned id and URL in an image block or as `featured_media`. Most sites refuse SVG uploads; use PNG/WebP.
- Recipes for block markup, menus, global styles, WooCommerce and WP-CLI: [reference.md](reference.md).

## Deeper WordPress work

For theme, block, plugin or performance development (code, not content), the official WordPress agent skills are the better fit. They are GPL-licensed, so this library lists them but doesn't bundle them. Install the ones needed:

```bash
npx skills add WordPress/agent-skills --skill wp-block-themes wp-patterns wp-wpcli-and-ops
```

Useful ones: `wp-wpcli-and-ops` (WP-CLI operations), `wp-block-themes` (theme.json, templates), `wp-patterns` (block patterns), `wp-block-development`, `wp-plugin-development`, `wp-performance`, `wp-playground` (throwaway test site), `wordpress-router` (figures out which applies).
