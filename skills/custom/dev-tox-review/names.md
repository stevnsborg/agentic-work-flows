# Resolving every name for a chemical

No source lists every name. Build a union from several, expand it by structure, then mine the retrieved papers for names you missed.

## Steps

1. **Identify.** Get CID, InChIKey and CAS number. `litkit.py mesh "<name>"` finds the MeSH descriptor or supplementary concept (entry terms, registry number). PubChem: `litkit.py pubchem "<name>"` (synonyms). ChEBI, ChEMBL, UniChem and OPSIN endpoints are below.
2. **Related substances, as separate labelled tiers:** salts, esters, hydrates, stereoisomers and racemates, isotopologues, technical mixtures and trade formulations, analogues named in the same regulation, and **metabolites** (e.g. MEHP, 5OH-MEHP, 5oxo-MEHP for DEHP). Synonym lists do not include metabolites. Take them from MeSH supplementary concepts, ChEBI relations, and reviews.
3. **Union the names** from MeSH, PubChem, ChEBI, ChEMBL and CAS Common Chemistry, keeping the source of each.
4. **Generate variants:** locants and brackets, hyphens and spaces, primes, Greek letters, British and American spelling, other languages, plural and plausible typos. Keep a variant only if it returns hits.
5. **Always search the identifiers as well as the words:** `[mh]` (MeSH), `[nm]` (supplementary concept) and `[rn]` (registry number). In the DEHP test the MeSH term alone missed 45% of the union of names.
6. **Mine** names from the abstracts of included records and add them. Repeat until a round adds none.

## Tier names so noise does not cost recall

| Tier | What | Searched |
|---|---|---|
| A | systematic names, trivial names, CAS, UNII, DTXSID, EC numbers | alone |
| B | ambiguous abbreviations and generic names (DEP, BPA, DBP, MBP, "dioctyl phthalate") | only with `AND` a chemical or class term, e.g. `DEP[tiab] AND phthalat*[tiab]` |
| C | vendor codes, formulas, catalogue numbers | held out of the main search; test each and promote any with relevant hits |

A bare tier B abbreviation can swamp a search: adding DBP, DnBP, MBP and MnBP to the DBP block raised it from 4,667 to 46,356 records (diastolic blood pressure, myelin basic protein). The reverse also holds: `BPA[tiab]` finds 3,749 records not found by the name or CAS number. So search tier B in context, don't drop it. Filtering synonyms improves precision at a recall cost (Hettne 2010: precision 0.20 to 0.67, recall 0.47 to 0.40), so tag names and keep the excluded ones, with reasons, in `names.csv`.

## Endpoints that were tested

| Purpose | URL |
|---|---|
| MeSH search | `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=mesh&term="<name>"&retmode=json`, then `esummary.fcgi?db=mesh&id=<uid>` (fields `ds_meshterms`, `ds_registrynumber`) |
| PubChem compound by name | `eutils ... esearch.fcgi?db=pccompound&term="<name>"[synonym]` |
| ChEMBL | `https://www.ebi.ac.uk/chembl/api/data/molecule/search.json?q=<name>` (`molecule_synonyms[]`) |
| ChEBI | `https://www.ebi.ac.uk/chebi/backend/api/public/es_search/?term=<name>`, then `/compound/CHEBI:<id>/` (names, CAS) |
| EBI OLS | `https://www.ebi.ac.uk/ols4/api/search?q=<name>&ontology=chebi&exact=true` (`exact_synonyms`) |
| UniChem | `https://www.ebi.ac.uk/unichem/rest/inchikey/<InChIKey>` (links PubChem, UNII, DTXSID) |
| OPSIN (name to structure) | `https://www.ebi.ac.uk/opsin/ws/<name>.json` |
| PubChem PUG REST (documented, not verified live) | `https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/<name>/synonyms/JSON`; at most 5 requests per second; it answered 503 ServerBusy throughout testing, so retry later |

Not reachable from this environment unless the user allows them: `id.nlm.nih.gov`, `cactus.nci.nih.gov`, `api-ccte.epa.gov` (CompTox, which holds deleted CAS numbers and DTXSIDs) and `opsin.ch.cam.ac.uk`. Deleted and alternate CAS numbers are in CAS Common Chemistry (non-commercial licence, check it first). If they are unavailable, say so in the limits.
