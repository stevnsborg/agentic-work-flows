---
name: feature-workflow
description: Runs the full feature loop from idea to reviewed change. Use when the user asks to build a feature end to end, or says "run the feature workflow". Chains grilling, spec-planner, tdd and code-reviewer.
disable-model-invocation: true
---

# Feature workflow

Take a feature from rough idea to a reviewed change. The user decides twice: the scope (step 1) and the plan (step 2). After the plan is approved, run steps 3 to 5 without stopping, unless something would change the approved scope or plan.

## Steps

1. **Clarify.** Use the `grilling` skill to pressure-test the idea until the scope is settled.
2. **Plan.** Delegate to the `spec-planner` agent. Show the user the plan, including where the tests attach, and get approval.
3. **Build.** Use the `tdd` skill: write a failing test, make it pass, repeat. Work in the plan's order. Approving the plan also approves its test seams, so ask again only for a seam that isn't in it.
4. **Review.** Delegate to the `code-reviewer` agent. Fix every blocking finding and do any refactoring here, with the tests passing, then re-review.
5. **Check.** Run the `pre-pr-check` skill.

## Output

A short summary: what was built, tests added, review result, and anything left open.
