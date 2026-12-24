# Workflow: spec-to-review

**Goal:** take a feature from rough idea to a reviewed, PR-ready change.

**Trigger:** manually, by running `/awf:feature-workflow` (or `/feature-workflow` inside this repo).

## Building blocks

| Kind  | Name | Role in this workflow |
|-------|------|-----------------------|
| skill | feature-workflow | Orchestrates the steps below |
| agent | spec-planner | Explore the code once and draft the plan |
| skill | grilling | Settle the open questions in the draft |
| skill | tdd | Implement in red-green-refactor steps |
| agent | code-reviewer | Review the diff for defects |
| skill | pre-pr-check | Final checklist before the PR |

## Steps

1. Explore and draft with `spec-planner`.
2. Clarify scope with `grilling`.
3. Write the plan to `docs/features/<slug>.md`; the user approves it and the test seams.
4. Run `/clear`, then `/awf:feature-workflow docs/features/<slug>.md`.
5. Implement with `tdd`, ticking off steps.
6. Review with `code-reviewer`; fix blockers (at most two re-reviews before asking).
7. Run `pre-pr-check`.

Small changes (one file, no design decision) skip to build and check.

## Inputs / outputs

- **Inputs:** a feature idea, or an approved plan file to resume.
- **Outputs:** a plan file, tested code, a review result, and a ready/blocked verdict.
