---
name: my-skill
description: One or two sentences saying what this skill does and WHEN to use it. Claude reads this to decide whether to load the skill, so name the triggers (phrases, file types, situations).
disable-model-invocation: true   # remove only if Claude must start it on its own
---

# My Skill

Copy this folder (`templates/skill`) to `skills/custom/<skill-name>/`, rename `name` above to match
the folder, then run `python3 scripts/link.py`.

## When to use

- ...

## Steps

1. ...

## Output

Describe what the skill should produce.

<!-- Put long reference material in sibling files (e.g. reference.md) and link
     to them from here, so it is only read when needed. Scripts go in scripts/. -->
