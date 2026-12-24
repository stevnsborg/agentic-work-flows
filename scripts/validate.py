#!/usr/bin/env python3
"""Sanity checks for the repo. Exits non-zero on any problem.

- every skill folder (third-party and custom) has a SKILL.md with `name` and `description` frontmatter
- every custom agent has `name` and `description` frontmatter
- frontmatter is valid YAML (needs PyYAML; skipped with a note if it isn't installed)
- `name` matches the skill folder or agent file name
- skills and agents that a SKILL.md or agent refers to exist here or are listed in EXTERNAL
- custom skills and agents don't tell Claude to use a skill only the user can start
- every vendored skill in the manifest exists on disk and its source is in the lock file
"""

import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

ROOT = Path(__file__).resolve().parent.parent
errors = []

# Names that skills may mention although this repo doesn't ship them.
EXTERNAL = {
    "clear", "compact",                     # Claude Code commands
    "docs", "docx", "pdf", "pptx", "xlsx",  # Anthropic skills, installed separately
    "triage",                               # optional; setup-matt-pocock-skills checks for it
    "skill-test",                           # skill-creator says not to use it
    "tmp",                                  # the /tmp path
}
# Skill tool with "x"  |  `x` skill, `x` or `y` skill, `x` agent, `x` subagent
USE_RE = re.compile(r'Skill tool with "([\w:-]+)"|`([a-z][\w:-]*)`(?: (?:or|and) `([a-z][\w:-]*)`)? (?:skill|agent|subagent)\b')
# `/x`
SLASH_RE = re.compile(r"`/([a-z][\w:-]*)`")


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None
    if yaml:
        try:
            data = yaml.safe_load(m.group(1))
        except yaml.YAMLError as e:
            errors.append(f"{path.relative_to(ROOT)}: invalid YAML frontmatter: {' '.join(str(e).split())}")
        else:
            if isinstance(data, dict):
                return data
            errors.append(f"{path.relative_to(ROOT)}: frontmatter is not a mapping")
    return {k: v.strip().strip("\"'") for k, v in re.findall(r"^([A-Za-z_][\w-]*):(.*)$", m.group(1), re.M)}


def check_frontmatter(path, expected_name, required=("name", "description")):
    keys = frontmatter(path)
    rel = path.relative_to(ROOT)
    if keys is None:
        errors.append(f"{rel}: missing YAML frontmatter")
        return
    for k in required:
        if k not in keys:
            errors.append(f"{rel}: frontmatter missing '{k}'")
    if "name" in keys and keys["name"] != expected_name:
        errors.append(f"{rel}: name '{keys['name']}' should be '{expected_name}'")
    return keys


def check_references(files, known, user_only):
    """files: {path: is_ours}. known: skill and agent names. user_only: skills Claude can't start."""
    for path, ours in files.items():
        text = path.read_text(encoding="utf-8")
        used = {n for groups in USE_RE.findall(text) for n in groups if n}
        rel = path.relative_to(ROOT)
        for name in sorted(used | set(SLASH_RE.findall(text))):
            bare = name.removeprefix("awf:")
            if bare not in known | EXTERNAL and ":" not in bare:
                errors.append(f"{rel}: refers to '{name}', which isn't in this repo (vendor it or add it to EXTERNAL)")
            elif ours and name in used and bare in user_only:
                errors.append(f"{rel}: uses '{name}', which only the user can start (disable-model-invocation)")


def main():
    manifest = json.loads((ROOT / "skills" / "manifest.json").read_text())
    lock_path = ROOT / "skills" / "skills.lock.json"
    lock = json.loads(lock_path.read_text()) if lock_path.exists() else {"sources": {}}

    files, known, user_only = {}, set(), set()

    def add(path, name, ours):
        fm = check_frontmatter(path, name) or {}
        files[path] = ours
        known.add(name)
        if str(fm.get("disable-model-invocation", "")).lower() == "true":
            user_only.add(name)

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
                add(skill_md, skill["name"], False)
                if skill.get("user_only"):
                    user_only.add(skill["name"])

    for d in (ROOT / "skills" / "custom").iterdir():
        if d.is_dir():
            if (d / "SKILL.md").is_file():
                add(d / "SKILL.md", d.name, True)
            else:
                errors.append(f"{d.relative_to(ROOT)}: missing SKILL.md")

    for f in (ROOT / "agents").glob("*.md"):
        add(f, f.stem, True)

    check_references(files, known, user_only)

    if not yaml:
        print("note: PyYAML not installed, YAML syntax not checked (pip install pyyaml)", file=sys.stderr)
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    main()
