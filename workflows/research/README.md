# Workflow: research

**Goal:** an evaluated, sourced report on a topic, at a cost you approved first.

**Trigger:** manually, `/awf:research <topic>`.

## Building blocks

| Kind  | Name | Role in this workflow |
|-------|------|-----------------------|
| skill | research | Frames, plans, estimates, evaluates and writes the report |
| agent | researcher | Searches one sub-question or checks claims, in its own context |

## Steps

1. Frame the question.
2. Show the plan and estimate; **wait for approval**.
3. Search with parallel `researcher` agents.
4. Evaluate, fill gaps.
5. Verify every claim; cut what has no support.
6. Write `research/<date>-<slug>.md`.
7. Suggest a printable PDF or Word report.

## Inputs / outputs

- **Inputs:** a topic or question.
- **Outputs:** a report file with sources, and estimate against actual effort.
