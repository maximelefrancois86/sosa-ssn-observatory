# Changelog

One entry per release; each release has its own DOI. The date of a release is the date of
its data (`explorer/data/meta.json`).

## 2026.12.14 — 2026-12-14

The release of the ESWC 2027 paper, numbered by the date of its data from now on.

- The works of the monthly watch of 2026-12-01 taken in: 461 works that cite a seed (the 15
  probable versions of earlier works and the 5 works found only by the text of a
  specification are left out); 178 open-access full texts, DOI or not, coded by Claude Sonnet
  5.5 subagents, the others from their abstract; the modelling patterns of the 51 new works
  that use SOSA/SSN by Claude Opus 5.5 agents. A work already coded keeps its coding.
- The names that the script classes as errors in the new works checked by hand.
- The knowledge graph: 3,426 works.

## 1.0.0 — 2026-11-14

First release.

- The works that cite a publication on SOSA/SSN (strata A to C, OpenAlex harvest of
  2026-11-07) or write its names in their full text (stratum D), with their codes: Claude
  Opus 5.5 where it coded the work, Claude Sonnet 5.5 otherwise; the modelling patterns by
  Claude Opus 5.5 agents, with a second agent coder on a sample; names, namespaces and
  simple results by script.
- The knowledge graph (`explorer/data/kg.ttl.gz`) and the data of the web application, without
  the quotations of the works.
- The web application, with SPARQL and Sparklis in the browser, and its container.
- The monthly watch of new works (`scripts/observatory_watch.py`; first run 2026-11-14).
