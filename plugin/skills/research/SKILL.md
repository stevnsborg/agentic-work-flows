---
name: research
description: Exhaustive research on a topic with an approved plan, a cost and effort estimate, source evaluation and a verified report. Start it with /research.
argument-hint: "<topic or question>"
disable-model-invocation: true
---

# Research

Plan, get approval, search widely, weigh the evidence, report. **No research starts before the user approves the plan.**

## 1. Frame

Work out the question, what the user will use the answer for, and the report that serves that use. Note scope (period, region, languages, exclusions). If a gap would change the plan, ask up to three questions in one go. You may run up to three quick searches to learn the terrain.

## Sources

Choose the tools yourself, but decide first whether each is needed. Start from web search. Add a connector only when it can give a sub-question something web search can't, such as peer-reviewed evidence or full-text passages. A topic with no scholarly angle needs none of the academic ones.

The table shows what each is good for. It is a guide, not a checklist.

| Need | Use |
|---|---|
| What studies conclude, clinical or social-science evidence | Consensus |
| Finding papers across disciplines, comparing methods and results | SciSpace |
| Exact passages from published journal articles | Wiley Scholar Gateway |
| Preprints, especially CS, maths and physics | alphaXiv |
| Biomedical and life-science literature (including fermentation, biocatalysis and toxicology), with open full text from PubMed Central | PubMed |
| Citation trails from a key paper, biomedical literature | Firecrawl research tools |
| Everything else: official sites, news, documentation, companies, law | Firecrawl or web search |

PubMed indexes biomedical and life sciences only. Use it when a sub-question touches those fields, and don't read an empty result as proof that nothing exists in chemistry, engineering or economics. Query it with a few key terms in PubMed syntax, not a sentence. Credit PubMed and give the DOI for every article you use from it.

Some connectors have usage limits (Wiley and Consensus among them). Check the allowance where a tool reports it, and keep their calls inside it. If a source is missing or runs out, say so in the report.

## Trusted sources

Read [trusted-sources.md](trusted-sources.md) before planning. It sets the trust tiers, preferred and rejected sources, and the user's own additions. Add sources the user names for this task.

## 2. Plan and estimate

Show this, then stop and wait:

- **Question and purpose**
- **Sub-questions:** each with where to look (primary sources first)
- **Tools:** the ones you picked, one line each on why, and any notable one you are leaving out
- **Trusted sources:** the ones you expect to rest on for this topic, so the user can add or reject some
- **Out of scope**
- **Report:** outline, length and format, shaped by the purpose (decision memo, comparison table, literature review, how-to)
- **Estimate:** researchers, searches, sources to read, tokens, wall-clock time, and any paid or limited tool calls per connector
- **Cheaper option:** what a lighter run would drop

Estimate from this table, adjusted to the topic. These figures are rough starting points, so give ranges.

| Depth | Researchers | Searches | Sources read | Total tokens | Time |
|---|---|---|---|---|---|
| Focused | 2-3 | 15-30 | 10-25 | 0.3-1M | 5-10 min |
| Standard | 4-6 | 40-80 | 30-60 | 1-3M | 10-25 min |
| Exhaustive | 7-12 | 80-200 | 60-150 | 3-8M | 25-60 min |

Default to Exhaustive; suggest less when the question doesn't need it. Name a price in money only if you have checked current prices.

End with: "Approve, change, or go cheaper?" Only a clear yes to this plan counts.

## 3. Search

Keep a search log from the first query, so the method report is built from records and not from memory. For every query, including framing and verification ones: tool, exact query text, filters, results returned, and whether it failed (rate limit, paywall, dead link). Researcher agents return their log with their findings.

Give each sub-question to its own `researcher` agent, in parallel. Pass the question, the purpose, the scope, the sources to use, the trust rules that apply and a search budget. Never put private details (names, emails, internal project facts) in a search unless the user approved that.

Without subagents, do the searches yourself, one sub-question at a time, keeping short notes per source.

## 4. Evaluate

- Judge each source: primary or secondary, who published it and why, date, and whether others only repeat it.
- A key claim needs two independent reliable (tier 2) sources or one authoritative (tier 1) source. Otherwise mark it unconfirmed.
- Search for evidence against the leading answer.
- Where sources disagree, show both and say which is stronger and why.
- Send new researchers after gaps. Stop when two rounds of searching add nothing that changes the answer.

You may add or drop a tool as findings come in; note why in the report. Ask first if it is paid or usage-limited and not in the approved plan.

If the work will exceed the approved estimate by more than a quarter, stop and ask.

## 5. Verify every claim

**Nothing goes in the report without support.** List every claim and finding, not only the ones the conclusion rests on. Each gets one of:

- **Sourced:** a link, plus the quote or figure that supports it and where in the source it is
- **Derived:** your own inference or calculation, with the reasoning or arithmetic and the sourced claims it builds on
- **Unconfirmed:** weak or single-source support, labelled as such, with what would settle it. The conclusion must not rest on it.

Anything that fits none of these is cut. Have fresh `researcher` agents, splitting the list between them, open the sources and check that each says what you say it says. Fix or drop what fails. Count this work in the estimate.

## 6. Report

Save to `research/<YYYY-MM-DD>-<slug>.md`, following the approved outline:

- **Answer first:** the conclusion or recommendation, with confidence (high, medium, low) and why
- **Findings:** per sub-question, each claim numbered, marked sourced, derived or unconfirmed, and tied to its evidence
- **Justification:** why the conclusion follows from the findings, the strongest case against it, and why that case doesn't win (or what it leaves open)
- **Evidence table:** claim number, supporting quote or figure, source and location, verification result
- **Disagreements and gaps**
- **Method report:** how the answer was reached, as set out in step 7
- **Effort:** estimate against actual (researchers, searches, sources, tokens if reported, time)
- **Sources:** title, link, date, trust tier

In the chat, give the answer in a few lines and point to the file.

## 7. Method report

Include this in every report by default, also for a quick or test run that skipped other steps. The user doesn't have to ask.

- **Screening counts:** results returned, unique sources after removing duplicates, seen by title only, abstract read, full text read, cited. Count from the search log; mark any figure you had to estimate.
- **Query log:** every query, word for word, with its tool, result count and failures
- **Sources not searched:** every relevant source or connector that was available and left unused, and why. Check the table under Sources.
- **Selection criteria:** the tests a candidate had to pass, and any score or weighting. State them before searching and put them in the plan. If the choice was judgment with no formula, say so.
- **Candidate table:** each serious candidate against each criterion, including those dropped and why
- **Why these won:** what set the selected cases apart from the closest ones left out
- **Limits:** what was not opened or checked, and any step of this skill that was skipped

## Printable copy

**Always end by suggesting a printable report of the findings,** and ask whether they want PDF or Word. If yes, build it from the saved report with the `pdf` or `docx` skill: title page, the same sections including the full evidence table, readable tables and page numbers, and source links written out so they survive printing. If that skill isn't installed, say how to get it (`npx skills add anthropics/skills --skill pdf`) and offer a print-ready HTML file instead. Create the file; leave the actual printing to the user.
