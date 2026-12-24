---
name: feature-workflow
description: Runs the full feature loop from idea to reviewed change. Use when the user asks to build a feature end to end, or says "run the feature workflow". Chains spec-planner, grilling, tdd and code-reviewer.
argument-hint: "<feature idea or plan file>"
disable-model-invocation: true
---

# Feature workflow

Take a feature from rough idea to a reviewed change. Stop and ask at each gate; do not skip ahead.

## Where to start

- **Given a plan file** in `docs/features/` with status `approved`: read it and go to **Build** at the first unchecked step. Don't plan or explore again.
- **Small change** (one file, no design decision): go to **Build**, then **Check**. No plan file.
- **Otherwise:** start at step 1.

## Steps

1. **Explore.** Delegate to the `spec-planner` agent for a draft plan. This is the one broad exploration of the code.
2. **Clarify.** Use the `grilling` skill on the idea and the draft's open questions until the scope is settled. Take facts from the draft; look up only what it doesn't cover.
3. **Write the plan** to `docs/features/<slug>.md`: status, goal, decisions, affected files, test seams, and steps as checkboxes with their checks. Ask the user to approve the plan and its test seams together. Then set status to `approved`.
4. **Hand off.** Tell the user to run `/clear` and then `/awf:feature-workflow docs/features/<slug>.md`, so the build starts from the plan and not from this conversation. Stop here unless they say to continue.
5. **Build.** Use the `tdd` skill: one failing test, then the code to pass it, in the plan's order. The approved seams count as agreed; ask again only for a new one. Tick each step when its check passes. Leave refactoring to review.
6. **Review.** Delegate to the `code-reviewer` agent with the plan file path. Fix every blocking finding, then re-review only those fixes. If findings still block after two re-reviews, ask the user.
7. **Check.** Run the `pre-pr-check` skill. Set the plan's status to `done`.

## Output

A short summary: what was built, tests added, review result, plan file, and anything left open.
