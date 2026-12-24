# Query blocks

Combine as `CHEM AND (TOX OR ANDRO) AND STAGE`. HUMAN, ANIMAL and INVITRO are **labels** applied to the results, not filters. The same strings are in [blocks.json](blocks.json) (`pubmed`, `europepmc`).

Tested on di-n-butyl phthalate (DBP) on 2026-12-24: CHEM 4,667 records; with the outcome and stage blocks 1,062; five landmark DBP/anogenital-distance papers all retrieved. Counts show size and overlap, not recall.

## CHEM (built per chemical from names.csv)

```
("<MeSH heading>"[mh] OR "<name>"[tiab] OR ... OR "<CAS>"[tiab] OR "<CAS>"[rn] OR "<UNII or SCR>"[nm])
```

- Tier A names go in alone. Tier B abbreviations go in only as `ABBR[tiab] AND <class term>[tiab]` (see [names.md](names.md)).
- Put metabolites in a second CHEM block (CHEM-M) and run it as a separate tier; label the results.

## PubMed blocks

### TOX

```
("Toxicity Tests"[mh] OR "Toxicokinetics"[mh] OR "Teratogens"[mh] OR "Teratogenesis"[mh] OR "Abnormalities, Drug-Induced"[mh] OR "Drug-Related Side Effects and Adverse Reactions"[mh] OR "Endocrine Disruptors"[mh] OR "Mutagenicity Tests"[mh] OR "Adverse Outcome Pathways"[mh] OR "Environmental Exposure"[mh] OR toxicity[sh] OR "adverse effects"[sh] OR "chemically induced"[sh] OR poisoning[sh] OR toxic*[tiab] OR teratogen*[tiab] OR embryotox*[tiab] OR fetotox*[tiab] OR foetotox*[tiab] OR genotox*[tiab] OR cytotox*[tiab] OR neurotox*[tiab] OR reprotox*[tiab] OR "adverse effect*"[tiab] OR "adverse outcome*"[tiab] OR "adverse outcome pathway*"[tiab] OR NOAEL[tiab] OR LOAEL[tiab] OR "benchmark dose"[tiab] OR malformation*[tiab] OR "birth defect*"[tiab] OR "congenital anomal*"[tiab] OR "endocrine disrupt*"[tiab] OR "endocrine-disrupt*"[tiab] OR EDC[tiab] OR EDCs[tiab])
```

### ANDRO

```
("Androgens"[mh] OR "Androgen Antagonists"[mh] OR "Androgen Receptor Antagonists"[mh] OR "Receptors, Androgen"[mh] OR "Testosterone"[mh] OR "Dihydrotestosterone"[mh] OR "Gonadal Steroid Hormones"[mh] OR "Endocrine Disruptors"[mh] OR "5-alpha Reductase Inhibitors"[mh] OR "Aromatase"[mh] OR "Steroid 17-alpha-Hydroxylase"[mh] OR "Anti-Mullerian Hormone"[mh] OR "Steroidogenic Factor 1"[mh] OR "Leydig Cells"[mh] OR "Sertoli Cells"[mh] OR "Hypospadias"[mh] OR "Cryptorchidism"[mh] OR "Disorders of Sex Development"[mh] OR "Urogenital Abnormalities"[mh] OR "Genital Diseases, Male"[mh] OR "Genital Diseases, Female"[mh] OR "Genitalia"[mh] OR "Sex Differentiation"[mh] OR "Sexual Development"[mh] OR "Sexual Maturation"[mh] OR "Puberty"[mh] OR "Puberty, Precocious"[mh] OR "Puberty, Delayed"[mh] OR "Virilism"[mh] OR "Feminization"[mh] OR "Gonadal Disorders"[mh] OR "Infertility"[mh] OR "Spermatogenesis"[mh] OR "Semen Analysis"[mh] OR "Ovarian Reserve"[mh] OR "Sex Ratio"[mh] OR "Nipples"[mh] OR "anogenital distance"[tiab] OR "anogenital index"[tiab] OR "ano-genital"[tiab] OR AGD[tiab] OR anoscrotal[tiab] OR anopenile[tiab] OR anoclitoral[tiab] OR anofourchetal[tiab] OR hypospadia*[tiab] OR cryptorchid*[tiab] OR "undescended test*"[tiab] OR "masculinization programming window"[tiab] OR "masculinisation programming window"[tiab] OR "programming window"[tiab] OR minipuberty[tiab] OR "mini-puberty"[tiab] OR "testicular dysgenesis"[tiab] OR androgen*[tiab] OR antiandrogen*[tiab] OR "anti-androgen*"[tiab] OR testosterone[tiab] OR dihydrotestosterone[tiab] OR "androgen receptor*"[tiab] OR "AR antagonis*"[tiab] OR steroidogen*[tiab] OR "adverse outcome pathway*"[tiab] OR "nipple retention"[tiab] OR "preputial separation"[tiab] OR balanopreputial[tiab] OR "genital malformation*"[tiab] OR "genital anomal*"[tiab] OR "reproductive tract"[tiab] OR "Leydig cell*"[tiab] OR "Sertoli cell*"[tiab] OR INSL3[tiab] OR "insulin-like factor 3"[tiab] OR "anti-Mullerian"[tiab] OR "sex hormone*"[tiab] OR "semen quality"[tiab] OR "sperm count*"[tiab] OR "sperm concentration"[tiab] OR "AR-CALUX"[tiab] OR "MDA-kb2"[tiab] OR "reporter gene assay*"[tiab] OR Tox21[tiab] OR ToxCast[tiab] OR H295R[tiab] OR "Hershberger"[tiab] OR "hormone receptor binding"[tiab] OR "puberty"[tiab] OR "pubertal"[tiab])
```

### STAGE

```
("Pregnancy"[mh] OR "Maternal Exposure"[mh] OR "Paternal Exposure"[mh] OR "Prenatal Exposure Delayed Effects"[mh] OR "Maternal-Fetal Exchange"[mh] OR "Embryonic Development"[mh] OR "Fetal Development"[mh] OR "Embryonic Structures"[mh] OR "Embryo, Mammalian"[mh] OR "Fetus"[mh] OR "Placenta"[mh] OR "Amniotic Fluid"[mh] OR "Fetal Blood"[mh] OR "Umbilical Cord"[mh] OR "Meconium"[mh] OR "Infant"[mh] OR "Lactation"[mh] OR "Milk, Human"[mh] OR "Breast Feeding"[mh] OR "Animals, Newborn"[mh] OR "Animals, Suckling"[mh] OR "Preconception Care"[mh] OR "Spermatozoa"[mh] OR "Oocytes"[mh] OR "Germ Cells"[mh] OR "Zygote"[mh] OR "Blastocyst"[mh] OR "Fertilization"[mh] OR "Embryo Implantation"[mh] OR "Organogenesis"[mh] OR "Peripartum Period"[mh] OR "Postpartum Period"[mh] OR "Pregnancy Complications"[mh] OR "Fetal Diseases"[mh] OR "Congenital Abnormalities"[mh] OR "Developmental Origins of Health and Disease"[mh] OR prenatal[tiab] OR perinatal[tiab] OR antenatal[tiab] OR postnatal[tiab] OR "in utero"[tiab] OR gestation*[tiab] OR pregnan*[tiab] OR matern*[tiab] OR paternal[tiab] OR preconception*[tiab] OR periconception*[tiab] OR gamete*[tiab] OR oocyte*[tiab] OR sperm*[tiab] OR embryo*[tiab] OR fetus*[tiab] OR fetal[tiab] OR foetus*[tiab] OR foetal[tiab] OR placenta*[tiab] OR amniotic[tiab] OR "cord blood"[tiab] OR "umbilical cord"[tiab] OR meconium[tiab] OR neonat*[tiab] OR newborn*[tiab] OR "new-born*"[tiab] OR infan*[tiab] OR toddler*[tiab] OR lactat*[tiab] OR breastfe*[tiab] OR "breast-fe*"[tiab] OR "breast milk"[tiab] OR "human milk"[tiab] OR offspring[tiab] OR "early life"[tiab] OR "early-life"[tiab] OR "developmental exposure*"[tiab] OR "first 1000 days"[tiab] OR "birth cohort*"[tiab] OR "mother-child"[tiab] OR "mother-infant"[tiab] OR "mother-offspring"[tiab] OR gestational[tiab] OR "first trimester"[tiab] OR "second trimester"[tiab] OR "third trimester"[tiab] OR fertilis*[tiab] OR fertiliz*[tiab] OR blastocyst*[tiab] OR "embryo transfer"[tiab] OR "IVF"[tiab])
```

### Evidence-type labels

Keyword-based and overlapping. Tag with them. For a strict animal filter use the SYRCLE filter (van der Mierden 2022, https://pmc.ncbi.nlm.nih.gov/articles/PMC9194806/; the PubMed string is at https://osf.io/q6uxs/), which this skill has **not** copied in.

```
HUMAN: (humans[mh] OR human*[tiab] OR women[tiab] OR woman[tiab] OR men[tiab] OR infant*[tiab] OR child*[tiab] OR cohort*[tiab] OR epidemiolog*[tiab] OR "case-control"[tiab] OR "cross-sectional"[tiab] OR "mother-child"[tiab] OR pregnant[tiab])
```

```
ANIMAL: (animals[mh] OR "Animal Experimentation"[mh] OR "Models, Animal"[mh] OR rat[tiab] OR rats[tiab] OR mouse[tiab] OR mice[tiab] OR murine[tiab] OR rodent*[tiab] OR rabbit*[tiab] OR zebrafish[tiab] OR "non-human primate*"[tiab] OR marmoset*[tiab] OR macaque*[tiab] OR sheep[tiab] OR "Wistar"[tiab] OR "Sprague-Dawley"[tiab] OR "in vivo"[tiab] OR animal[tiab] OR animals[tiab] OR dams[tiab])
```

```
INVITRO: ("In Vitro Techniques"[mh] OR "Cells, Cultured"[mh] OR "Cell Line"[mh] OR "High-Throughput Screening Assays"[mh] OR "Organoids"[mh] OR "Embryonic Stem Cells"[mh] OR "in vitro"[tiab] OR "cell line*"[tiab] OR "cell culture*"[tiab] OR "reporter gene"[tiab] OR "transactivation"[tiab] OR "AR-CALUX"[tiab] OR "MDA-kb2"[tiab] OR "H295R"[tiab] OR Tox21[tiab] OR ToxCast[tiab] OR "explant*"[tiab] OR organoid*[tiab] OR "ex vivo"[tiab] OR "high-throughput"[tiab] OR "in silico"[tiab] OR QSAR[tiab])
```

## Notes for PubMed

- `[mh]` explodes the MeSH tree. `"Infant"[mh]` covers birth to 23 months; add `"Child, Preschool"[mh]` only to go past 2 years.
- Queries over about 3,600 characters fail as GET (HTTP 414). Use POST (`litkit.py count` does) or the web UI.
- A search returns at most 9,999 records. Split larger ones by date range.
- Not MeSH descriptors, so search as free text: testicular dysgenesis, anogenital distance, minipuberty, masculinisation programming window. "Pregnant Women" is now "Pregnant People".
- Several headings are pharmacological actions only (Androgens, Androgen Antagonists, Endocrine Disruptors, Teratogens). They worked with `[mh]`; `[mh]` was not compared with `[pa]`.

## Europe PMC

The matching blocks are under `europepmc` in blocks.json. Differences that lose records if ignored:

- `KW:` does **not** explode MeSH trees. `KW:"Genital Diseases, Male"` returned fewer records than `KW:"Hypospadias"` alone, so list the child headings. Do not use `MESH:`.
- An unknown field name returns 0 hits, not an error. A wildcard inside quotes returns 0, so expand such phrases by hand.
- `CHEM:"<name>"` is a usable chemical annotation field. Add `SRC:PPR` for preprints; run `SRC:MED` and `SRC:PPR` separately.
- Page with `cursorMark`, `pageSize` up to 1000, and stop on an empty page.

## Known gaps

- No validated published filter exists for the developmental stage or for toxicology as a whole; these blocks are built from MeSH and from the NASEM 2017 phthalate and anogenital distance protocols (human https://www.ncbi.nlm.nih.gov/books/NBK453255/, animal https://www.ncbi.nlm.nih.gov/books/NBK453251/) and Escrivá 2020 (endocrine-disruptor filter).
- The 34% of DBP records that match neither the outcome nor the stage block were not read. They are mostly analytical or environmental papers, but that is not checked.
