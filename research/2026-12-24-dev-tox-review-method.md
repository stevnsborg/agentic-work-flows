# Method for a recall-first review of toxicological and androgenic effects in early human development

Date: 2026-12-24. Built as the skill `dev-tox-review` (see `skills/custom/dev-tox-review/`).

## Answer

Build the review as a tiered search, not one query: resolve every chemical name from several sources, combine them as `CHEM AND (TOX OR ANDRO) AND STAGE`, and run the weaker tiers too, because the stage requirement alone removes about three quarters of a chemical's records. Screen with "unsure means include", chase citations from every included record, and keep every unconfirmed paper in a separate DOI, title and journal list. **Confidence: high** for the search design and the free-API behaviour (tested live); **moderate** for recall, because no gold standard for this topic exists; **low** for PubChem, which answered 503 throughout.

The result is an AI-assisted, human-verified evidence map. It cannot meet COSTER or OHAT in full (C1).

## Findings

Labels: **S** sourced, **D** derived, **U** unconfirmed. Researcher reports are summarised; I reproduced C10, C11 and C12 myself.

| # | Claim | Label |
|---|---|---|
| C1 | COSTER 3.1 and OHAT expect two independent human title/abstract reviewers; OHAT and the Navigation Guide search Embase, Scopus, Web of Science and Biosis, which have no free equivalent. | S |
| C2 | CEE 5.0 §6.3.1: only records that clearly fail the criteria are excluded; doubtful ones proceed, and those still unclear after full text are listed in an appendix. This is the basis for the candidate list. | S |
| C3 | OHAT requires that 100% of a set of known relevant studies is retrieved by the search; COSTER 2.3 requires strategies that prioritise sensitivity. | S |
| C4 | OHAT is still the 4 March 2019 version ("living document"; NTP page modified 2026-03-17). | S |
| C5 | AI screening needs human oversight and reporting of tool, version and judgements (Cochrane, Campbell, JBI, CEE 2025 position statement). Pooled title/abstract sensitivity 0.92 across 18 studies; a preprint found best recall 83.9% and two identical runs differing on 94 records. No accepted minimum recall, and none tested on toxicology. | S (meta-analysis), U (preprint) |
| C6 | Safeguards in screening.md (recall-first prompt, union of two passes, calibration, audit of exclusions) are my inference from C5, not a standard. | D |
| C7 | Names: no source is complete. MeSH heading alone missed 45% of the DEHP name union in PubMed; `BPA[tiab]` added 3,749 records beyond name and CAS; abbreviations DBP, DnBP, MBP, MnBP raised the DBP block from 4,667 to 46,356. | S (live PubMed counts by the researcher; DBP count reproduced) |
| C8 | Filtering synonyms raised precision (0.20 to 0.67) and cut recall (0.47 to 0.40) in one dictionary study, so names are tagged, not deleted. | S (Hettne 2010) |
| C9 | Metabolites are not in synonym lists; they need MeSH supplementary concepts, ChEBI relations and mining. | S/D |
| C10 | For DBP, PubMed: CHEM 4,667; with the outcome and stage blocks 1,062 (23%). | S (reproduced, same counts) |
| C11 | Requiring a stage term alone drops 76%; the outcome term alone 35%. | S (researcher; consistent with C10) |
| C12 | `litkit.py` works: MeSH entry terms for DEHP, PubMed count 1,977 for `"84-74-2"[rn]`, 40 backward references from the seed paper via OpenAlex. | S (run in this session) |
| C13 | Citation chasing: Cochrane MR000026 found reference checking added 2.5% to 42.7% of included studies; TARCiS, one audit: 44% via backward, 7% via forward searching (second-hand figure). | S / U |
| C14 | Coverage of the same seed paper: OpenAlex 1,765 citing works by filter (count field says 1,836), Crossref 1,371 (count only), Europe PMC 1,021, PubMed 442. Hence the union of two indexes. | S |
| C15 | OpenAlex needs a key for cursor paging; page paging works below 10,000. Crossref returned 429 often on list calls. Europe PMC `/references` and `/citations` return no DOIs; the `CITES:` and `REFFED_BY:` queries do. | S |
| C16 | Europe PMC does not explode MeSH trees and fails silently on unknown fields and quoted wildcards. | S |
| C17 | The animal filter (SYRCLE) was not copied in; the HUMAN, ANIMAL and INVITRO blocks are untested keyword labels. | U |
| C18 | No validated published filter for the developmental stage or for toxicology as a whole was found. | U (absence of evidence) |
| C19 | PubChem synonyms and deleted CAS numbers are documented but not verified live. | U |

## Justification

The design follows from C2 and C3 (retain doubtful records; prove sensitivity on a test set) and from C7 and C11 (names and the stage term are where records are lost). The strongest case against: tiers 2 to 4 enlarge the screening load (DBP: about 2.8 times tier 1 for tier 2 to 3) and most extra records will be irrelevant. That does not win because the review's stated aim is recall, and tier 4 is optional for the user. What it leaves open is how much relevant material sits in the 34% of DBP records matching neither block (not read).

## Disagreements and gaps

- Two numbers differ between sources of the same seed paper (OpenAlex 1,765 vs 1,836 citing works); both are reported.
- OpenAlex rate-limit headers did not match its documentation; the design does not rely on them.
- No study measures the recall gain from synonym expansion, or from citation chasing, for toxicology or early development.
- Not read in full: ROSES forms, PRISMA-ScR items, PRESS, RAISE, the Navigation Guide method paper, the SYRCLE PubMed string, three review papers on anogenital distance (snippets only).

## Method report

**Screening counts** (from researcher logs; approximate where marked): web and paper searches run about 30; pages scraped about 30; API calls about 350 (NCBI about 190, Europe PMC about 35, OpenAlex, Crossref, EBI and PubChem the rest) (estimated); full texts read 12; cited in this report: about 25 sources.

**Query log:** kept by each researcher and quoted in their reports in the session; the 30 searches covered review standards (13), citation APIs (4), search terms (5) and synonyms (8), plus 1 framing search by me. The full text of the queries is not copied here, which is a gap.

**Failures:** PubChem 503 on every `pug` and `pug_view` call; Crossref 429 on list calls; NCBI 429 five times (retried); OpenAlex 400 and 401 on the limits noted; proxy 403 for `id.nlm.nih.gov`, `cactus.nci.nih.gov`, `api-ccte.epa.gov`, `opsin.ch.cam.ac.uk`, `comptox.epa.gov`, `api.semanticscholar.org`, and `pmc.ncbi.nlm.nih.gov` by curl.

**Sources not searched:** Consensus, SciSpace, Wiley Scholar Gateway and alphaXiv (a method design needs documentation, not study findings; Consensus and Wiley have usage limits); Embase, Scopus, Web of Science, Biosis (paid, no access); CompTox and CAS Common Chemistry (blocked or licence unchecked).

**Selection criteria** (stated in the plan): supported by a standard or official documentation; runs with tools available here; favours finding more over screening less. Judgement, no score.

**Why these won:** COSTER, OHAT and CEE gave the rules; CEE alone gave the rule for doubtful records. OpenAlex and Europe PMC were chosen for citation chasing because they hold citing lists with DOIs; Crossref gives only a count of citing works and PubMed covers fewer.

**Limits:** step 5 of /research (fresh researchers re-opening each source) was **not run** for this report; I verified C10 to C12 myself. Researcher claims C1 to C9 and C13 to C16 rest on their own reading of the sources. The skill has not been run on a real review; only the pieces were tested (script, counts).

## Effort

| | Estimate | Actual |
|---|---|---|
| Researchers | 4-5 | 4 |
| Searches | 40-60 | about 30 searches plus about 350 API calls |
| Sources read | 25-40 | about 30 pages, 12 in full |
| Tokens | 1-2M | about 0.84M in the four researchers, plus this session |
| Time | 10-20 min | about 25 min wall clock (PubChem retries and rate limits) |

## Sources

Tier 1: [OHAT Handbook](https://ntp.niehs.nih.gov/research/assessments/noncancer/handbook); [COSTER](https://zenodo.org/records/3903115/files/COSTER%20-%20Accepted%20Proof.pdf); [CEE Guidelines 5.0](https://environmentalevidence.org/wp-content/uploads/2022/10/CEE-Guidelines-Version-5.0-051022.pdf); PRISMA 2020 (PMC8007028) and PRISMA-S (PMC8270366); [TARCiS](https://eprints.whiterose.ac.uk/id/eprint/214348/8/Hirt_etal_BMJ_Guidances_On_Terminology_AAM.pdf); NCBI E-utilities, OpenAlex, Europe PMC and Crossref documentation; PubChem PUG REST documentation; [NASEM 2017 protocols](https://www.ncbi.nlm.nih.gov/books/NBK453251/).
Tier 2: [AI position statement 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12603384/); [screening meta-analysis](https://pubmed.ncbi.nlm.nih.gov/42499245/); Hettne 2010 (PMC2848622); Akhondi 2015 (PMC4646925); Escrivá 2020, Environ Int; van der Mierden 2022 (PMC9194806); Gusenbauer 2024; Stansfield 2025 (PMC12302543); Cochrane MR000026.
Tier 3 (leads only): the scoping-review and guideline-triage preprints; BibliZap (summary only).
PubMed was used for article counts and metadata; cite its DOIs when quoting papers.
