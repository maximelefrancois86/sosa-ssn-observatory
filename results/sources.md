# Semantic Scholar against the OpenAlex candidate corpus

Semantic Scholar harvest `2026-11-07T1353`, OpenAlex corpus of `results/scoping.md`; computed by `scripts/compare_sources.py`. Same work: equal DOI, or equal normalised title within one year.

- Distinct citing papers in Semantic Scholar: 2397; already OpenAlex candidates: 2025 (84.5 %); not in the OpenAlex corpus: 372 papers, **348 distinct works** (scripts/dedupe.py)
- Of these, by the strata rule (review/101): A 83, B 77, C 188; with a full text in S2ORC (items, read and coded like the candidates): 38 (A 12, B 12, C 14); the others are not in the analyses yet
- Citation records with citation contexts: 1597 of 2905 (55.0 %)

## Per seed

| seed | citing papers in Semantic Scholar | in the OpenAlex corpus | not in it |
|---|---|---|---|
| ssn-xg-report-2011 | 197 | 157 | 40 |
| sso-2010 | 175 | 142 | 33 |
| compton-2012 | 1573 | 1372 | 201 |
| cox-2017-oosf | 102 | 41 | 61 |
| w3c-rec-2017 | not found | — | — |
| w3c-rec-2017-hal | not found | — | — |
| janowicz-2019 | 555 | 491 | 64 |
| janowicz-2018-ssrn | not found | — | — |
| haller-2019 | 278 | 249 | 29 |
| taylor-2019-revamped | 25 | 20 | 5 |

