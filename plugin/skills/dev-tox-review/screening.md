# Screening: recall first

The aim is to lose as few relevant records as possible. Precision is bought back later by a human.

## Rules

1. **Unsure means include.** A record advances unless the title and abstract clearly fail the criteria. This is the CEE rule: only records that clearly do not meet them are excluded, and doubtful ones go forward (CEE Guidelines 5.0, section 6.3.1).
2. **No abstract:** screen on title and MeSH terms. Still unclear: it stays, as `unretrievable`, in the candidate list.
3. **Unparseable or failed model output advances.** Never drop a record because a call failed.
4. **Two independent passes** by different models or prompts. The union advances.
5. **Calibrate:** run the passes on the known-relevant set from step 3 of the skill and report sensitivity and the full confusion matrix. If any known paper is excluded, change the prompt and rerun; do not carry on.
6. **Audit:** draw a random sample of excluded records (at least 100 per tier, or all if fewer) and read them. Show the user the sample and the number wrongly excluded.
7. **Log** the model name and version, the prompt, the date and every AI judgement. Keep prompts in `research/<slug>/screening-prompts.md`.

## Inclusion criteria (edit in the plan)

Include a record if it reports, or plausibly reports, on the chemical (or a metabolite) **and** a toxicological or androgenic or anti-androgenic effect or mechanism **and** exposure or outcome in early development (see the skill's defaults). Label human, animal, in vitro or review. Reviews and risk assessments are kept as sources of references and chased.

## What the evidence says about AI screening

- A 2026 meta-analysis of 18 studies found title and abstract sensitivity 0.92 (95% CI 0.81-0.96) and specificity 0.94 (https://pubmed.ncbi.nlm.nih.gov/42499245/). Most studies are clinical; none found is on toxicology or early development.
- In a scoping-review preprint no AI workflow found everything (best recall 83.9%), and two identical runs differed on 94 records, 29 of them eligible. So run twice and take the union.
- Cochrane, Campbell, JBI and CEE (2025 position statement, https://pmc.ncbi.nlm.nih.gov/articles/PMC12603384/) require human oversight, justification for the review at hand, and reporting of tool, version and judgements.
- No source gives an accepted minimum recall. Treat your calibration result as the figure to report.
