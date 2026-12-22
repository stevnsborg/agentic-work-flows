# Evals

Small behaviour checks for the plugin's skills and agents. They are not part of the installed plugin.

```bash
claude plugin eval . --trust-plugin --scaffold --no-publish --ablation none --model opus -j 5 --max-cost-usd 5 --allow-tools Edit
```

Each full run (5 cases, 3 runs each) uses your own Claude usage: about $2 at API prices with Opus. Add `--case <name> --runs 1` for a quick check. Run `scripts/link.py` first, because the cases load `plugin/`.

| Case | Checks |
|---|---|
| `review-coverage` | `code-reviewer` reports all four planted bugs, including the uncertain one |
| `brief-is-not-caveman` | "be brief" gives a short, normal answer without `caveman` |
| `simple-bug-stays-simple` | a one-line bug is fixed without the full `diagnosing-bugs` loop |
| `hard-bug-uses-loop` | an intermittent failure does load `diagnosing-bugs` |
| `short-owner-email` | a short reply is correct and plain, makes no unmarked promises for the board, and doesn't load `humanizer` |
