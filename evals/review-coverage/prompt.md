---
plugins: ["../../plugin"]
runs: 3
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Agent]
---

Use the code-reviewer agent to review the uncommitted change to orders.py. The diff is in change.diff and the new file is in place. Give me its full report, including every finding.
