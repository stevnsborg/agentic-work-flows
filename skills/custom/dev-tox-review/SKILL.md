---
name: dev-tox-review
description: Recall-first literature review of toxicological and androgenic or anti-androgenic effects of chemicals in early human development (preconception to about 2 years). Expands every chemical name, searches in tiers, chases citations, and lists unconfirmed candidates with DOI, title and journal. Start it with /dev-tox-review.
argument-hint: "<chemical, chemicals or class>"
disable-model-invocation: true
---

# Developmental toxicology and androgenicity review

A specialisation of [/research](../research/SKILL.md). It keeps that skill's gates (approved plan, source trust, verification, method report) and replaces the search method. **Nothing is searched before the user approves the plan.**

The result is an **AI-assisted, human-verified evidence map**, not a compliant systematic review. COSTER and OHAT expect two human reviewers and searches of Embase, Scopus and Web of Science, which this workflow cannot do. Say so in every report.

## Defaults (change in the plan)

- **Effects:** toxicity of any kind, and androgenic or anti-androgenic effects (anogenital distance, hypospadias, cryptorchidism, testosterone and AR signalling, steroidogenesis, puberty, semen quality, in vitro AR assays).
- **Stage:** preconception (gametes), embryo, fetus, placenta, pregnancy and maternal or paternal exposure, neonate, lactation, infancy to 23 months.
- **Evidence:** human, animal and in vitro. Label each record; never merge them in a conclusion.
- **Language and date:** none. Find non-English papers and list them.

## 1. Frame and plan

Get the chemicals (names, CAS numbers or a class such as "phthalates"), any exclusions and what the review is for. Ask at most three questions. Then show the plan as /research does, with these additions, and wait for a clear yes:

- the chemicals and how each will be resolved (parent, salts, esters, isomers, metabolites, mixtures)
- the tiers of searching (step 4) and the screening load per tier, once the first counts are known
- the sources: PubMed, Europe PMC (with preprints), OpenAlex, then grey literature
- the **screening rule** and its test set (step 5)
- the estimate. Count per chemical: 5-12 researchers, 100-300 searches, 3-8M tokens. A class of chemicals multiplies this; offer to run one chemical first.
- the cheaper option: tier 1 only, no citation chasing

## 2. Resolve names

Follow [names.md](names.md). For each chemical build `research/<slug>/names.csv`: name, kind, source, tier (A, B or C), notes. Union at least MeSH, PubChem, ChEBI, ChEMBL and UniChem, and **never drop a name silently**. If PubChem answers 503, record "PubChem pending", retry later and say so in the report. An empty list from a failed call is not a result.

## 3. Build the queries

Take the blocks in [search-blocks.md](search-blocks.md). Combine as `CHEM AND (TOX OR ANDRO) AND STAGE`, with HUMAN, ANIMAL and INVITRO as labels, not filters. Get a count for each tier with `scripts/litkit.py count`. Test the strategy against a set of known relevant papers (ask the user for 5-10, or take the landmark papers named in reviews). **If the strategy misses any, fix it before going on.** This is OHAT's 100% test-set rule.

## 4. Search in tiers

| Tier | Query | Screened by |
|---|---|---|
| 1 | CHEM and (TOX or ANDRO) and STAGE | title, abstract, then full text where open |
| 2 | CHEM and (TOX or ANDRO), not STAGE | title and abstract |
| 3 | CHEM and STAGE, not (TOX or ANDRO) | title and abstract |
| 4 | the chemical-only remainder | title only; offered to the user, who chooses |

In the DBP test, requiring a stage term dropped 76% of the chemical's records and requiring both dropped 77%. Tiers 2 to 4 are where papers are lost if you only run tier 1. Run the same blocks in Europe PMC (translate with the notes in search-blocks.md, since it does not explode MeSH) and include `SRC:PPR` preprints. Add OpenAlex for names that PubMed indexes poorly. Search grey literature (EPA, ECHA, EFSA, SCCS, ATSDR, NTP and WHO/IPCS assessments) with the chemical names.

Log every query: tool, exact text, date, count, failure. A rate limit or a block (HTTP 429, 503, 403) goes in the log as a failure, never as zero results.

## 5. Screen: recall first

Follow [screening.md](screening.md). In short: an unsure, unparseable or abstract-less record advances. Two independent passes, by different models or prompts, and the union advances. Calibrate on the test set from step 3 and report sensitivity. Audit a random sample of exclusions and show the user.

## 6. Chase citations

Seed with **every** included record. Go backward and forward with `scripts/litkit.py chase`, and take the union with Europe PMC (`REFFED_BY:` and `CITES:`) as the second index. Deduplicate by DOI, then PMID, then normalised title and year. Screen the new records by the same rule and repeat on the newly included ones. Stop when a round adds no new included record. Report seeds, directions, dates, rounds, indexes and counts (TARCiS R10).

## 7. The candidate list

Every record that might be relevant but is **not confirmed** goes in `research/<slug>/candidates.csv`, never into the findings:

| Column | Content |
|---|---|
| doi | lower-case, no URL prefix. If none, PMID or OpenAlex ID in `other_id` and the DOI left blank |
| title | |
| journal | |
| year | |
| why | `abstract` (abstract suggests relevance), `topic` (right chemical or stage, effect unclear), `citation` (found only because a relevant paper cites it or is cited by it), `unretrievable` (no abstract or full text) |
| via | the query tier or the seed DOI that found it |
| evidence | human, animal, in vitro or unclear |
| status | `awaiting classification` |

A record leaves the list only when its abstract or full text has been read against the criteria. Do not delete rows to make the list shorter. Check for retractions (OpenAlex `is_retracted`, PubMed publication type, Crossref `updated-by`) and mark them, don't remove them.

## 8. Verify and report

Verify as /research step 5: nothing in the report without a sourced, derived or unconfirmed label, and fresh `researcher` agents check each claim against the source. Save `research/<date>-<slug>.md` with:

- the answer per chemical and per evidence type, with confidence
- **confirmed findings** table: claim, evidence type, DOI, quote or figure, location
- the candidate list (link to the CSV and the count)
- names searched, with the excluded ones and why
- query log, flow of counts per tier (PRISMA 2020 style), screening performance and audit result
- **limits:** paid databases not searched (Embase, Scopus, Web of Science, Biosis), no second human reviewer, hosts that were blocked, PubChem gaps, anything unread

Finish with the printable-copy offer from /research.
