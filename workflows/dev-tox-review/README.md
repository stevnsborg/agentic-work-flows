# Workflow: dev-tox-review

**Goal:** a recall-first literature review of toxicological and androgenic or anti-androgenic effects of chemicals in early human development, with every chemical name searched and every unconfirmed candidate listed by DOI, title and journal.

**Trigger:** manually, `/awf:dev-tox-review <chemical, chemicals or class>`.

It specialises [research](../research/README.md) and keeps its gates: an approved plan and estimate, trust tiers, claim verification and a method report.

## Building blocks

| Kind | Name | Role in this workflow |
|------|------|-----------------------|
| skill | dev-tox-review | Plans, resolves names, searches in tiers, screens, chases citations, reports |
| skill | research | The framework it specialises (plan, evaluate, verify, report) |
| agent | researcher | Searches one chemical or tier, checks claims; has PubMed access |
| script | `skills/custom/dev-tox-review/scripts/litkit.py` | MeSH and PubChem names, PubMed counts, OpenAlex citation chasing |

## Steps

1. Frame; show the plan and estimate; **wait for approval**.
2. Resolve every name per chemical (parent, salts, esters, isomers, metabolites, abbreviations), tiered A/B/C, nothing dropped silently.
3. Build `CHEM AND (TOX OR ANDRO) AND STAGE` and test it against known relevant papers.
4. Search four tiers in PubMed, Europe PMC (with preprints) and OpenAlex, plus grey literature.
5. Screen recall-first: unsure means include, two passes with the union, audit of exclusions.
6. Chase citations backward and forward from every included record until a round adds nothing.
7. Write the candidate list: DOI, title, journal, why it is only a candidate.
8. Verify claims; write the report with the method report and limits.

## Inputs / outputs

- **Inputs:** chemicals (names, CAS numbers or a class), optional known relevant papers, scope changes.
- **Outputs:** in `research/`: `<date>-<slug>.md` (report), `<slug>/names.csv`, `<slug>/candidates.csv`, the query log and screening prompts.

## Limits

An AI-assisted, human-verified evidence map, not a compliant systematic review. No Embase, Scopus, Web of Science or Biosis; no second human reviewer. The design and its evidence are in [research/2026-12-24-dev-tox-review-method.md](../../research/2026-12-24-dev-tox-review-method.md).

Hosts that must be reachable: eutils.ncbi.nlm.nih.gov, www.ebi.ac.uk, api.openalex.org, api.crossref.org, pubchem.ncbi.nlm.nih.gov (often answers 503; retry).
