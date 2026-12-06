# WordPress recipes

All commands are `python3 <skill-dir>/scripts/wp_rest.py ...`. Add `--apply` to anything that writes.

## Block markup basics

Content in the block editor is HTML with block comments. Keep each opening comment paired with its closing one, and keep the JSON in the comment valid.

```html
<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">Fresh every morning</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>We bake from 5 am. <a href="/menu/">See today's menu</a>.</p>
<!-- /wp:paragraph -->

<!-- wp:image {"id":123,"sizeSlug":"large","linkDestination":"none"} -->
<figure class="wp-block-image size-large"><img src="https://example.com/wp-content/uploads/hero.webp" alt="Loaves on the counter" class="wp-image-123"/></figure>
<!-- /wp:image -->

<!-- wp:buttons -->
<div class="wp-block-buttons"><!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="/contact/">Book a table</a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons -->

<!-- wp:columns -->
<div class="wp-block-columns"><!-- wp:column -->
<div class="wp-block-column"><!-- wp:paragraph --><p>Left</p><!-- /wp:paragraph --></div>
<!-- /wp:column -->
<!-- wp:column -->
<div class="wp-block-column"><!-- wp:paragraph --><p>Right</p><!-- /wp:paragraph --></div>
<!-- /wp:column --></div>
<!-- /wp:columns -->
```

- The markup inside a block must match what the block would save, or the editor shows "This block contains unexpected or invalid content". Copy an existing block from the page and change its text rather than writing from memory.
- Classic-editor sites (no `<!-- wp:` comments in content) take plain HTML.
- Page builders (Elementor, Divi, WPBakery, Beaver Builder) keep layout in post meta or shortcodes, not in `content`. Editing `content` there will not change what visitors see, or will break the layout. Tell the user and use the builder, unless it's a plain text change in a text module they confirm is safe.

## Featured image

```bash
wp_rest.py upload hero.webp --alt "Loaves on the counter at dawn" --apply      # -> {"id": 123, ...}
wp_rest.py update posts 57 --set featured_media=123 --apply
```

## Site title, tagline and settings

```bash
wp_rest.py request GET /wp/v2/settings
wp_rest.py request POST /wp/v2/settings --data '{"title": "Bakery Nord", "description": "Sourdough since 1998"}' --apply
```

## Menus (block themes use navigation; classic themes use menus)

```bash
# Block themes: the header menu is a wp_navigation post containing navigation-link blocks
wp_rest.py list navigation --fields id,title,status
wp_rest.py get navigation 7 --raw content > nav.html      # edit <!-- wp:navigation-link {...} /--> entries
wp_rest.py update navigation 7 --content-file nav.html --apply

# Classic themes (WordPress 5.9+)
wp_rest.py list menus --fields id,name,locations
wp_rest.py list menu-items --param menus=3 --fields id,title,url,menu_order,parent
wp_rest.py create menu-items --title "Menu" --set menus=3 --set url=https://example.com/menu/ --set menu_order=4 --apply
```

## Global styles (block themes: colours, fonts, spacing)

```bash
wp_rest.py request GET /wp/v2/themes --param status=active             # theme slug, and whether it's a block theme
wp_rest.py request GET /wp/v2/global-styles/themes/<theme-slug>        # the theme's defaults
# The site's own overrides live in a wp_global_styles post. Its id is linked from the active theme's
# "_links" -> "wp:user-global-styles".
wp_rest.py get global-styles <id>
wp_rest.py update global-styles <id> --set 'styles={"color":{"background":"#fffdf7","text":"#1e1e1e"}}'
```

`--set styles=...` replaces the whole `styles` object. Read the current value first, merge your change into it, and send the merged object. Preview such changes on a staging site or WordPress Playground first when you can.

## Templates and template parts (block themes)

```bash
wp_rest.py list templates --fields id,slug,title,source
wp_rest.py get template-parts "<theme-slug>//header" --raw content > header.html
```

Template ids contain `//`. Editing one saves a user customisation that overrides the theme file; restoring the backup or "Clear customizations" in the Site Editor undoes it.

## Custom CSS

Classic themes: Appearance > Customize > Additional CSS is stored in a `custom_css` post and isn't exposed by default REST routes. Block themes: global styles accept `"css"` inside `styles`. If neither works, ask the user to paste it in the admin, or use WP-CLI.

## WooCommerce

Product routes are under `/wc/v3/` and need WooCommerce REST keys (consumer key and secret) rather than an Application Password on many setups. Read with `wp_rest.py request GET /wc/v3/products --param per_page=20`. Be extra careful with prices and stock: confirm every change with the user.

## WP-CLI (when there is shell or SSH access)

```bash
wp --ssh=user@host/path/to/wordpress option get blogname
wp db export backup-$(date +%F).sql          # before anything risky
wp post list --post_type=page --fields=ID,post_title,post_status
wp post get 42 --field=post_content > about.html
wp post update 42 about.html                 # content from file
wp search-replace 'http://old.example' 'https://example.com' --dry-run --all-tables
wp cache flush
```

Always `--dry-run` search-replace first. For anything beyond this, install the `wp-wpcli-and-ops` skill (see SKILL.md).

## WordPress.com hosted sites

Sites on WordPress.com plans without plugins may not accept Application Passwords at `/wp-json`. Use the WordPress.com connector or MCP server if the user has one, or the public API at `https://public-api.wordpress.com/wp/v2/sites/<site>/...` with OAuth. Otherwise, prepare the content and hand it to the user to paste.

## Test safely

To try a risky change first, spin up a throwaway copy with WordPress Playground (`npx @wp-playground/cli server`) or a staging site from the host, and point `WP_URL` at it.
