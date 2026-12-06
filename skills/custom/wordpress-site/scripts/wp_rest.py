#!/usr/bin/env python3
"""Safely read and change a live WordPress site through its REST API. Standard library only.

Credentials come from the environment (or a .env-style file given with --env-file):
    WP_URL            https://example.com           (site root, no /wp-json)
    WP_USER           the WordPress username
    WP_APP_PASSWORD   an Application Password (Users > Profile > Application Passwords)

Every command that changes the site is a DRY RUN unless you pass --apply. Before any change to an
existing object, the current version is saved to ./wp-backups/<host>/ so it can be restored.

Usage:
    wp_rest.py check                                   # who am I, roles, site name, WP version hints
    wp_rest.py list pages [--search about] [--status draft] [--fields id,title,link,status]
    wp_rest.py get pages 42 [--raw content > page.html]
    wp_rest.py backup pages 42
    wp_rest.py update pages 42 --content-file page.html [--title "New"] [--set excerpt="..."] [--apply]
    wp_rest.py create posts --title "Hello" --content-file post.html [--status draft] [--apply]
    wp_rest.py upload hero.webp --alt "Bakery counter at dawn" [--title ...] [--caption ...] [--apply]
    wp_rest.py restore wp-backups/example.com/pages-42-20261206-101500.json [--apply]
    wp_rest.py request GET /wp/v2/settings
    wp_rest.py request POST /wp/v2/settings --data '{"title": "New name"}' [--apply]

TYPE is a REST collection under /wp/v2 (posts, pages, media, categories, tags, users, comments,
menus, menu-items, navigation, blocks, templates, template-parts, global-styles, ...) or a full
route starting with "/" such as /wc/v3/products.
"""

import argparse
import base64
import difflib
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

# Fields a backup restores. Anything else in the backup is kept for reference only.
RESTORABLE = ["title", "content", "excerpt", "status", "slug", "parent", "menu_order", "template",
              "categories", "tags", "featured_media", "meta", "comment_status", "ping_status",
              "sticky", "format", "alt_text", "caption", "description", "styles", "settings"]


class Site:
    def __init__(self, url, user, password):
        self.root = url.rstrip("/")
        self.host = (urllib.parse.urlparse(self.root).netloc or "site").replace(":", "_")
        token = base64.b64encode(f"{user}:{password.replace(' ', '')}".encode()).decode()
        self.auth = {"Authorization": f"Basic {token}"}
        self.base = None

    def api(self, route):
        if self.base is None:
            self.base = self.root + "/wp-json"
        route = route if route.startswith("/") else "/wp/v2/" + route
        return self.base + route

    def call(self, method, route, data=None, params=None, body=None, headers=None):
        url = self.api(route)
        if params:
            url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
        hdrs = {**self.auth, "Accept": "application/json", **(headers or {})}
        if data is not None:
            body = json.dumps(data).encode()
            hdrs["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=body, headers=hdrs, method=method)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read()
                total = r.headers.get("X-WP-Total")
                return (json.loads(raw) if raw else None), total
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            if e.code == 404 and self.base.endswith("/wp-json") and not looks_like_json(text):
                # Sites without pretty permalinks only answer on ?rest_route=
                self.base = self.root + "/?rest_route="
                return self.call(method, route, data, params, body, headers)
            hint = {401: "check WP_USER / WP_APP_PASSWORD (Application Password, not the login password)",
                    403: "the user lacks the capability, or a security plugin/firewall blocks the REST API"}.get(e.code, "")
            if e.code == 401 and "rest_not_logged_in" in text:
                hint = ("WordPress received no login at all (a wrong password gives 'incorrect_password'). The web "
                        "server is probably stripping the Authorization header: on Apache/LiteSpeed add "
                        "'RewriteRule .* - [E=HTTP_AUTHORIZATION:%{HTTP:Authorization}]' near the top of .htaccess, "
                        "or a security plugin/firewall is blocking REST logins.")
            sys.exit(f"error: {method} {route} -> HTTP {e.code}. {hint}\n{text[:1500]}")
        except urllib.error.URLError as e:
            sys.exit(f"error: cannot reach {url}: {e.reason}")


def looks_like_json(text):
    try:
        json.loads(text)
        return True
    except ValueError:
        return False


def load_env(path):
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def site_from_env(args):
    if args.env_file:
        load_env(args.env_file)
    missing = [k for k in ("WP_URL", "WP_USER", "WP_APP_PASSWORD") if not os.environ.get(k)]
    if missing:
        sys.exit(f"error: set {', '.join(missing)} (see the docstring at the top of this script)")
    return Site(os.environ["WP_URL"], os.environ["WP_USER"], os.environ["WP_APP_PASSWORD"])


def raw(field):
    """REST fields are either plain values or {"raw": ..., "rendered": ...} objects."""
    if isinstance(field, dict):
        return field.get("raw", field.get("rendered"))
    return field


def item_route(type_, id_):
    return f"{type_.rstrip('/')}/{id_}"


def save_backup(site, type_, id_, obj):
    folder = Path(os.environ.get("WP_BACKUP_DIR", "wp-backups")) / site.host
    folder.mkdir(parents=True, exist_ok=True)
    safe_type = type_.strip("/").replace("/", "_")
    stem = f"{safe_type}-{str(id_).replace('/', '_')}-{datetime.now():%Y%m%d-%H%M%S}"
    path, n = folder / f"{stem}.json", 1
    while path.exists():  # never overwrite an earlier backup
        n += 1
        path = folder / f"{stem}-{n}.json"
    path.write_text(json.dumps({"type": type_, "id": id_, "saved": datetime.now().isoformat(timespec="seconds"),
                                "object": obj}, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def show_diff(before, after, label):
    before, after = (before or ""), (after or "")
    if before == after:
        print(f"  {label}: unchanged")
        return
    diff = list(difflib.unified_diff(str(before).splitlines(), str(after).splitlines(),
                                     f"{label} (live)", f"{label} (new)", lineterm="", n=2))
    print("\n".join(diff[:200]) + ("\n  ... diff truncated" if len(diff) > 200 else ""))


def parse_sets(pairs):
    out = {}
    for p in pairs or []:
        k, _, v = p.partition("=")
        try:
            out[k] = json.loads(v)
        except json.JSONDecodeError:
            out[k] = v
    return out


def build_payload(args):
    payload = parse_sets(args.set)
    if args.title is not None:
        payload["title"] = args.title
    if args.content_file:
        payload["content"] = Path(args.content_file).read_text(encoding="utf-8")
    if getattr(args, "status", None):
        payload["status"] = args.status
    return payload


# ---- commands -------------------------------------------------------------------------------

def cmd_check(site, args):
    info, _ = site.call("GET", "/", params={"_fields": "name,description,url,home,namespaces"})
    me, _ = site.call("GET", "users/me", params={"context": "edit", "_fields": "id,name,slug,roles,capabilities"})
    caps = me.get("capabilities", {})
    print(json.dumps({
        "site": info.get("name"), "url": info.get("home") or info.get("url"),
        "user": me.get("slug"), "roles": me.get("roles"),
        "can": {c: bool(caps.get(c)) for c in ("edit_pages", "edit_posts", "publish_posts", "upload_files",
                                                "edit_theme_options", "manage_options", "activate_plugins")},
        "namespaces": info.get("namespaces"),
    }, indent=2))


def cmd_list(site, args):
    params = {"per_page": args.per_page, "context": "edit", "_fields": args.fields}
    if args.search:
        params["search"] = args.search
    if args.status:
        params["status"] = args.status
    for kv in args.param or []:
        k, _, v = kv.partition("=")
        params[k] = v
    items, total = site.call("GET", args.type, params=params)
    for it in items if isinstance(items, list) else [items]:
        print(json.dumps({k: raw(v) for k, v in it.items()}, ensure_ascii=False))
    if total and int(total) > len(items):
        print(f"# showing {len(items)} of {total}; use --per-page (max 100) or --param page=2", file=sys.stderr)


def cmd_get(site, args):
    obj, _ = site.call("GET", item_route(args.type, args.id), params={"context": "edit"})
    if args.raw:
        sys.stdout.write(str(raw(obj.get(args.raw, ""))))
    else:
        print(json.dumps(obj, indent=2, ensure_ascii=False))


def cmd_backup(site, args):
    obj, _ = site.call("GET", item_route(args.type, args.id), params={"context": "edit"})
    print(f"saved {save_backup(site, args.type, args.id, obj)}")


def cmd_update(site, args):
    payload = build_payload(args)
    if not payload:
        sys.exit("error: nothing to change (use --content-file, --title, --status or --set key=value)")
    route = item_route(args.type, args.id)
    live, _ = site.call("GET", route, params={"context": "edit"})
    print(f"{'APPLY' if args.apply else 'DRY RUN'}: update {route} ({raw(live.get('title')) or live.get('slug', '')})")
    for k, v in payload.items():
        show_diff(raw(live.get(k)) if not isinstance(v, (dict, list)) else json.dumps(live.get(k), indent=1),
                  v if not isinstance(v, (dict, list)) else json.dumps(v, indent=1), k)
    if live.get("status") == "publish":
        print("  note: this item is PUBLISHED; the change will be live immediately")
    if not args.apply:
        print("dry run only. Re-run with --apply to write.")
        return
    print(f"backup: {save_backup(site, args.type, args.id, live)}")
    res, _ = site.call("POST", route, data=payload)
    print(f"updated {route}: status={res.get('status')} link={res.get('link')}")


def cmd_create(site, args):
    payload = build_payload(args)
    payload.setdefault("status", "draft")
    print(f"{'APPLY' if args.apply else 'DRY RUN'}: create in {args.type}")
    print(json.dumps({k: (v[:300] + "..." if isinstance(v, str) and len(v) > 300 else v) for k, v in payload.items()},
                     indent=2, ensure_ascii=False))
    if not args.apply:
        print("dry run only. Re-run with --apply to write.")
        return
    res, _ = site.call("POST", args.type, data=payload)
    print(f"created {args.type}/{res.get('id')}: status={res.get('status')} link={res.get('link')}")


def cmd_upload(site, args):
    f = Path(args.file)
    mime = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
    meta = {k: v for k, v in {"alt_text": args.alt, "title": args.title, "caption": args.caption}.items() if v}
    print(f"{'APPLY' if args.apply else 'DRY RUN'}: upload {f.name} ({mime}, {f.stat().st_size // 1024} KB) {meta}")
    if not args.alt:
        print("  warning: no --alt text; add one for accessibility unless the image is purely decorative")
    if not args.apply:
        print("dry run only. Re-run with --apply to upload.")
        return
    res, _ = site.call("POST", "media", body=f.read_bytes(), headers={
        "Content-Type": mime, "Content-Disposition": f'attachment; filename="{f.name}"'})
    if meta:
        res, _ = site.call("POST", f"media/{res['id']}", data=meta)
    print(json.dumps({"id": res["id"], "url": res.get("source_url"), "alt": res.get("alt_text")}, indent=2))


def cmd_restore(site, args):
    b = json.loads(Path(args.backup).read_text(encoding="utf-8"))
    route = item_route(b["type"], b["id"])
    payload = {k: raw(b["object"][k]) if k in ("title", "content", "excerpt", "caption", "description")
               else b["object"][k] for k in RESTORABLE if k in b["object"]}
    live, _ = site.call("GET", route, params={"context": "edit"})
    print(f"{'APPLY' if args.apply else 'DRY RUN'}: restore {route} from {b['saved']}")
    for k in ("title", "content", "excerpt", "status"):
        if k in payload:
            show_diff(raw(live.get(k)), payload[k], k)
    if not args.apply:
        print("dry run only. Re-run with --apply to restore.")
        return
    print(f"backup of current state: {save_backup(site, b['type'], b['id'], live)}")
    res, _ = site.call("POST", route, data=payload)
    print(f"restored {route}: status={res.get('status')}")


def cmd_request(site, args):
    method = args.method.upper()
    params = dict(kv.partition("=")[::2] for kv in args.param or [])
    data = json.loads(args.data) if args.data else None
    if method == "GET":
        res, _ = site.call("GET", args.route, params=params or None)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return
    print(f"{'APPLY' if args.apply else 'DRY RUN'}: {method} {args.route} {json.dumps(data, ensure_ascii=False)[:1000]}")
    if not args.apply:
        print("dry run only. Re-run with --apply to send.")
        return
    try:  # back up the target first if it is readable
        live, _ = site.call("GET", args.route, params={"context": "edit"})
        print(f"backup: {save_backup(site, args.route, 'request', live)}")
    except SystemExit:
        print("  (no readable object at this route to back up)")
    res, _ = site.call(method, args.route, data=data, params=params or None)
    print(json.dumps(res, indent=2, ensure_ascii=False)[:4000])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--env-file", help="read WP_URL / WP_USER / WP_APP_PASSWORD from this file")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check")
    p = sub.add_parser("list")
    p.add_argument("type")
    p.add_argument("--search")
    p.add_argument("--status", help="publish, draft, private, any ...")
    p.add_argument("--per-page", type=int, default=20)
    p.add_argument("--fields", default="id,title,slug,status,link,modified")
    p.add_argument("--param", action="append", help="extra query parameter key=value")
    p = sub.add_parser("get")
    p.add_argument("type")
    p.add_argument("id")
    p.add_argument("--raw", metavar="FIELD", help="print only this field's raw value (e.g. content)")
    p = sub.add_parser("backup")
    p.add_argument("type")
    p.add_argument("id")
    for name in ("update", "create"):
        p = sub.add_parser(name)
        p.add_argument("type")
        if name == "update":
            p.add_argument("id")
        p.add_argument("--title")
        p.add_argument("--content-file", help="file with the new content (block markup / HTML)")
        p.add_argument("--status", help="draft, pending, private, publish, future")
        p.add_argument("--set", action="append", metavar="KEY=VALUE", help="any field; VALUE may be JSON")
        p.add_argument("--apply", action="store_true")
    p = sub.add_parser("upload")
    p.add_argument("file")
    p.add_argument("--alt")
    p.add_argument("--title")
    p.add_argument("--caption")
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("restore")
    p.add_argument("backup")
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("request")
    p.add_argument("method")
    p.add_argument("route", help="full REST route, e.g. /wp/v2/settings")
    p.add_argument("--data", help="JSON body")
    p.add_argument("--param", action="append", help="query parameter key=value")
    p.add_argument("--apply", action="store_true")

    args = ap.parse_args()
    site = site_from_env(args)
    globals()[f"cmd_{args.cmd}"](site, args)


if __name__ == "__main__":
    main()
