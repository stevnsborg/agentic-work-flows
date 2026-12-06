#!/usr/bin/env python3
"""Sanity checks for the repo. Exits non-zero on any problem.

- every skill folder (third-party and custom) has a SKILL.md with `name` and `description` frontmatter
- every custom agent has `name` and `description` frontmatter
- every vendored skill in the manifest exists on disk and its source is in the lock file
- every MCP server folder has an mcp.json mapping server names to a command, and a uv.lock
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []


def frontmatter_keys(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None
    return set(re.findall(r"^([A-Za-z_][\w-]*):", m.group(1), re.M))


def check_frontmatter(path, required=("name", "description")):
    keys = frontmatter_keys(path)
    rel = path.relative_to(ROOT)
    if keys is None:
        errors.append(f"{rel}: missing YAML frontmatter")
        return
    for k in required:
        if k not in keys:
            errors.append(f"{rel}: frontmatter missing '{k}'")


def check_mcp_servers():
    base = ROOT / "mcp-servers"
    if not base.is_dir():
        return
    for d in sorted(p for p in base.iterdir() if p.is_dir()):
        rel = d.relative_to(ROOT)
        cfg = d / "mcp.json"
        if not cfg.is_file():
            errors.append(f"{rel}: missing mcp.json")
            continue
        try:
            entry = json.loads(cfg.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{rel}/mcp.json: invalid JSON: {e}")
            continue
        if not isinstance(entry, dict) or not entry:
            errors.append(f"{rel}/mcp.json: must be an object of server name -> config")
            continue
        for name, conf in entry.items():
            if not isinstance(conf, dict) or not isinstance(conf.get("command"), str):
                errors.append(f"{rel}/mcp.json: server '{name}' needs a string 'command'")
        if (d / "pyproject.toml").is_file() and not (d / "uv.lock").is_file():
            errors.append(f"{rel}: missing uv.lock (run `uv lock` there)")


def main():
    manifest = json.loads((ROOT / "skills" / "manifest.json").read_text())
    lock_path = ROOT / "skills" / "skills.lock.json"
    lock = json.loads(lock_path.read_text()) if lock_path.exists() else {"sources": {}}

    for source in manifest["sources"]:
        base = ROOT / "skills" / "third-party" / source["repo"].replace("/", "__")
        vendored = [s for s in source["skills"] if s.get("vendor", True)]
        if vendored and source["repo"] not in lock["sources"]:
            errors.append(f"{source['repo']}: not in skills.lock.json (run scripts/sync_skills.py)")
        for skill in vendored:
            skill_md = base / skill["name"] / "SKILL.md"
            if not skill_md.is_file():
                errors.append(f"{skill_md.relative_to(ROOT)}: missing")
            else:
                check_frontmatter(skill_md)

    for d in (ROOT / "skills" / "custom").iterdir():
        if d.is_dir():
            if (d / "SKILL.md").is_file():
                check_frontmatter(d / "SKILL.md")
            else:
                errors.append(f"{d.relative_to(ROOT)}: missing SKILL.md")

    for f in (ROOT / "agents").glob("*.md"):
        check_frontmatter(f)

    check_mcp_servers()

    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    main()
