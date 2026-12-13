#!/usr/bin/env python3
"""A small client for the association system's API (pyABF database), standard library only.

    oa_api.py login --url https://host --email me@example.dk     password (and 2FA code) prompted
    oa_api.py whoami
    oa_api.py get /associations/7/payments/arrears [--out file]
    oa_api.py post|patch|put|delete PATH [--json '{...}'] --yes
    oa_api.py ask 7 "question"                                    the board assistant
    oa_api.py logout

The session (URL and cookie) is kept in .oa-service/session in the current directory, readable by
the user only. Writes need --yes, so an agent has to ask before it changes anything.
"""

from __future__ import annotations

import argparse
import getpass
import http.cookiejar
import json
import os
import stat
import sys
import urllib.error
import urllib.request
from pathlib import Path

STATE = Path(".oa-service") / "session"
COOKIE = "abf_session"


def load() -> dict:
    if not STATE.exists():
        sys.exit("Not logged in: run `oa_api.py login --url ... --email ...` first")
    return json.loads(STATE.read_text())


def save(state: dict) -> None:
    STATE.parent.mkdir(exist_ok=True)
    gi = STATE.parent / ".gitignore"
    if not gi.exists():
        gi.write_text("*\n")
    STATE.write_text(json.dumps(state))
    os.chmod(STATE, stat.S_IRUSR | stat.S_IWUSR)


def call(state: dict, method: str, path: str, body: dict | None = None, raw: bool = False):
    url = state["url"].rstrip("/") + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/json")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if state.get("cookie"):
        req.add_header("Cookie", f"{COOKIE}={state['cookie']}")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            payload = r.read()
            cookie = _cookie(r)
            if raw:
                return payload, cookie
            return (json.loads(payload) if payload else None), cookie
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")
        try:
            detail = json.loads(detail).get("detail", detail)
        except ValueError:
            pass
        sys.exit(f"{e.code} {method} {path}: {detail}")


def _cookie(resp) -> str | None:
    for header in resp.headers.get_all("Set-Cookie") or []:
        c = http.cookiejar.split_header_words([header])
        for name, value in (c[0] if c else []):
            if name == COOKIE:
                return value
    return None


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    lg = sub.add_parser("login")
    lg.add_argument("--url", required=True)
    lg.add_argument("--email", required=True)
    sub.add_parser("whoami")
    sub.add_parser("logout")
    g = sub.add_parser("get")
    g.add_argument("path")
    g.add_argument("--out")
    for verb in ("post", "patch", "put", "delete"):
        w = sub.add_parser(verb)
        w.add_argument("path")
        w.add_argument("--json", default=None)
        w.add_argument("--yes", action="store_true", help="the user has approved this change")
    a = sub.add_parser("ask")
    a.add_argument("association_id", type=int)
    a.add_argument("question")
    args = p.parse_args()

    if args.cmd == "login":
        state = {"url": args.url}
        body = {"email": args.email, "password": getpass.getpass("Password: ")}
        req = urllib.request.Request(state["url"].rstrip("/") + "/auth/login", data=json.dumps(body).encode(),
                                     method="POST", headers={"Content-Type": "application/json"})
        try:
            resp = urllib.request.urlopen(req, timeout=30)
        except urllib.error.HTTPError as e:
            if e.code == 401 and b"two_factor_required" in e.read():
                body["code"] = input("Two-factor code: ").strip()
                req = urllib.request.Request(req.full_url, data=json.dumps(body).encode(), method="POST",
                                             headers={"Content-Type": "application/json"})
                resp = urllib.request.urlopen(req, timeout=30)
            else:
                sys.exit(f"Login failed ({e.code})")
        state["cookie"] = _cookie(resp)
        if not state["cookie"]:
            sys.exit("Login succeeded but no session cookie came back")
        save(state)
        print(json.dumps(json.loads(resp.read()), indent=2, ensure_ascii=False))
        return

    state = load()
    if args.cmd == "whoami":
        out, _ = call(state, "GET", "/auth/me")
    elif args.cmd == "logout":
        call(state, "POST", "/auth/logout")
        STATE.unlink(missing_ok=True)
        print("Logged out")
        return
    elif args.cmd == "get":
        if args.out:
            payload, _ = call(state, "GET", args.path, raw=True)
            Path(args.out).write_bytes(payload)
            print(f"Saved {len(payload)} bytes to {args.out}")
            return
        out, _ = call(state, "GET", args.path)
    elif args.cmd == "ask":
        out, _ = call(state, "POST", f"/associations/{args.association_id}/assistant", {"question": args.question})
    else:
        if not args.yes:
            sys.exit(f"Refused: {args.cmd.upper()} {args.path} changes data. Show it to the user, and add --yes "
                     "once they approve.")
        body = json.loads(args.json) if args.json else None
        out, _ = call(state, args.cmd.upper(), args.path, body)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
