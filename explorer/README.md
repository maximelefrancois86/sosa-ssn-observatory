# SOSA/SSN Usage Observatory

A static web application on the use of the W3C/OGC SOSA/SSN ontology: every work that cites a
publication on SOSA/SSN or writes its names, with its codes; the key figures, recomputed in
the browser; the methodology and the glossary of every code; and the knowledge graph, in a
SPARQL editor and in Sparklis. It only reads published data. It is not the screening
application (`../app/`, login-protected).

The codes are made by a language model on a codebook (Claude Sonnet 5.5 coded every work;
Claude Opus 5.5 coded a subset, and where it did, its answers are used); the modelling
patterns by Claude Opus 5.5 agents from excerpts; the name classes and simple-result forms by
script. Each code says who made it (`coded_by`, `prov:wasAttributedTo`).

## Views

| Address | Content |
|---|---|
| `#/` | overview: counts by stratum and year, engagement, data downloads |
| `#/works?…` | the works, with facets, text search, sorting, CSV export; the filters are kept in the address (`stratum=A\|B`, `year=2018-2023`, `q=…`, `p.time=resultTime-literal`, `fig=<figure key>`, `term=<IRI>`, `sort=-year`). On a wide screen the facets and the results scroll apart, each with its own scrollbar; on a phone they are stacked |
| `#/work/<id>` | one work (`openalex:W…` or `s2orc:…`): metadata, codes, and the answers with their quotations (in the public version, the anchors of the quotations), read from the knowledge graph |
| `#/figures?theme=<slug>` or `?open=<key>` | the key figures, by theme, each recomputed from `works.json` and linked to its works |
| `#/terms` | SOSA/SSN terms (resolved IRIs) by version used; all coded works or the works that use SOSA/SSN |
| `#/methodology?g=<group>:<code>` | how the observatory is built, then the glossary; `g=` scrolls to a group or a code and marks it |
| `#/sparql`, `?ex=<n>` or `?query=…` | Sparklis on the knowledge graph, with its YASGUI view (SPARQL editor) and history; the examples of `examples.js` and the queries other pages link to open in YASGUI and run; the frame takes the height of its content, so that the page scrolls as one (`#/sparklis` leads here) |
| `vocab.html` (the "Vocabulary" entry of the menu bar) | the documentation of the vocabulary `slr:` (pyLODE, `scripts/linked_data.py`): the figure of the data model, the competency questions, the classes, properties and named individuals, and the code lists (SKOS concept schemes); its menu bar is the explorer's. Written by `make public` only: served from this folder, the entry leads nowhere |

Any set of works of `figures.json` can be listed with `#/works?fig=<key>`, key figure or not
(e.g. `#/works?fig=hyp-users`); only the key figures are shown on the key figures page.

The menu bar stays at the top of the window. Every code shown (facets, tables, work pages, key
figures) has its definition as a tooltip (`title`) and as an accessible description
(`aria-describedby`, pointing to the hidden `#defs`), and, where it is a link, leads to its
glossary entry. The footer gives the date of the data and the licence, CC BY 4.0.

## Serving it

Any static HTTP server; from this folder:

```sh
python3 -m http.server 8795        # then http://127.0.0.1:8795/
```

Opening `index.html` as a file does not work (the data are fetched). Relative paths only: the
site works under any prefix (it is published under https://ci.mines-stetienne.fr/sosa-ssn-observatory/).
The SPARQL engine, Oxigraph 0.5.13 compiled to WebAssembly, is loaded from jsDelivr
(`https://cdn.jsdelivr.net/npm/oxigraph@0.5.13/web.js`, about 4 MB) only when a view needs it;
the browser needs `DecompressionStream` and module workers (current Chrome, Firefox, Safari).

## Data

`data/` is generated, never edited by hand:

```sh
cd slr && python3 -I scripts/build_kg.py                     # with the quotations
cd slr && python3 -I scripts/build_kg.py --public DIR        # without them, with their anchors (what is published)
```

- `data/works.json`: one record per candidate work (strata A to D), with the codes of the
  language model (`scripts/hypothetical_findings.py`), the modelling patterns
  (`scripts/pattern_coding.py`), the name classes and simple-result forms found by script
  (`scripts/usage_patterns.py`), `flagged_venue` and `term_iris`, the terms resolved to IRIs.
  `flagged_venue` is true when the publisher or the journal of the work is on the lists of
  predatoryjournals.org, in the snapshot that `protocol/venue-risk.toml` names (2026-11-07;
  the rules of `scripts/venue_risk.py`, the list's name and date in `method.json`
  `facts.venue_flag`). The lists name whole publishers, so every journal of a listed publisher
  is flagged; the flag is the opinion of that list, not of the observatory, and flagged works
  are kept and counted like the others. (The Norwegian Register for Scientific Journals, a
  second signal, is reported apart in `results/venue-risk.md`, not in the flag.)
- `data/figures.json`: every figure of `results/macros.tex` and every set of works the scripts
  export, with the works behind it, as a list or as a filter on `works.json`
  (`{"all": [{"field", "eq"|"ne"|"in"|"has": value}]}`), which the application evaluates. The
  key figures carry `main: true`, `label`, `group`, `order`, and may carry `sub` (a heading in
  the group), `of` (the key of the figure the share is computed on) and `code` (`[glossary
  group, code]`). Their list is `key_figures()` of `build_kg.py`.
- `data/method.json`: the glossary (`glossary`: groups of `{code, def}`, from
  `protocol/codebook.toml`, `protocol/patterns-codebook.md`, `scripts/usage_patterns.py`,
  `protocol/namespace-history.toml`, `protocol/seeds.toml`, `protocol/venue-risk.toml`) and the
  facts the methodology states (`facts`: agreement of the second coder of the patterns, the list
  and snapshot of the venue flag…). `build_kg.py` warns about a
  code of the data that has no definition.
- `data/meta.json`: date, licence (`license`, `license_name`), number of works and triples,
  whether the quotations are included, the number of quotation anchors and of those located
  (`quotation_anchors`), the base IRI of the graph (`base`) and its prefixes
  (`prefixes`), the vocabulary and its version, and the order of the code lists and of their
  concepts (`code_lists`, that of the codebooks, for the vocabulary page). The application and
  the SPARQL examples take their prefixes from there.
- `data/kg.ttl.gz`: the knowledge graph (Turtle, gzip): FaBiO, CiTO, PRISM, FRBR, MOD, DCTERMS,
  DCAT (the dataset node `kg:dataset`, with `dcterms:license`), FOAF, PROV-O, Web Annotation
  (the quotation anchors, below), SKOS (every closed value of the codes is a `skos:Concept` of a code
  list, a `skos:ConceptScheme` per question or family of codes: a coding points to its concepts
  with `slr:code` and keeps its values as literals, `slr:value`), and the observatory's `slr:`
  vocabulary (https://w3id.org/sosa-ssn-observatory/vocab, version 1.1). Works, terms, codes,
  persons, venues and every class and property used have an `rdfs:label` (for Sparklis); see
  the docstring of `scripts/build_kg.py`.

## Quotation anchors

Each answer of the coders quotes the work as evidence (up to three quotations per answer of the
language model, two per modelling pattern). The quotations are not ours to publish: the public
graph gives each one by an anchor, `slr:QuoteAnchor` (a Web Annotation `oa:SpecificResource`),
from which anyone holding the work can check it, and which reproduces no text:

```turtle
@base <https://w3id.org/sosa-ssn-observatory/kg/> .
<coding/KEY> slr:evidence <quote/KEY2> .                      # an answer (slr:Coding) and one of its quotations
<quote/KEY2> a slr:QuoteAnchor ;
    oa:hasSource <work/W…> ;                                  # the work (owl:sameAs its DOI and OpenAlex record)
    slr:quoteLength "142"^^xsd:nonNegativeInteger ;           # characters of the normalised quotation
    slr:quoteSha256 "…64 hexadecimal digits…" ;               # SHA-256 of the normalised quotation
    oa:hasSelector [ a oa:TextPositionSelector ;              # where the observatory's normalised text holds it
        oa:start "5120"^^xsd:nonNegativeInteger ; oa:end "5262"^^xsd:nonNegativeInteger ] .
```

- **The normalisation** (`normalise()` of `scripts/verify_quote.py`, which `build_kg.py` uses):
  Unicode NFKC, then lowercase, then every character other than the ASCII letters `a`–`z` and
  digits `0`–`9` removed: spaces and line breaks, punctuation, hyphens (so a word hyphenated at a
  line end is joined again), accented and non-Latin letters. It is the normalisation of the
  scripts that check the quotations against the texts (`model_code.py`, whitespace, case and
  hyphenation aside), with NFKC first, so that ligatures (`ﬁ`), superscripts and composed
  accents read the same in every extraction.
- **The hash**: SHA-256 of the normalised quotation (its ASCII bytes), 64 lowercase hexadecimal
  digits; **the length**: its number of characters.
- **The position** (`oa:start`, `oa:end`: characters counted from 0, the end excluded, as in
  Web Annotation; the first occurrence) is in the normalised text the coder read, which is not
  published: the body of the work without its bibliography as the observatory extracted it
  (S2ORC, or the open-access PDF: `scripts/build_items.py`), or the OpenAlex abstract (as
  rebuilt from its inverted index) for a coding from the abstract; the modelling patterns, coded
  from excerpts of the body, are located in the body. A quotation the observatory does not find
  in that text (about 1 %) has no position, only its length and hash; one with no letter or
  digit has length 0.
- The anchor IRI, `kg:quote/<key>`, is the same in the private build, which also types it
  with the quotation's text; the public graph has no quoted text.

To check a quotation, with the work at hand (a PDF converted to text, the publisher's page):

1. normalise the passage you think was quoted (NFKC, lowercase, keep only `a`–`z` and `0`–`9`);
2. hash it with SHA-256;
3. compare with the `slr:quoteSha256` of the anchors of the work (and its length with
   `slr:quoteLength`); the position tells where to look, roughly, if your text is extracted
   like the observatory's.

```sh
python3 -c 'import hashlib, re, sys, unicodedata; n = re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKC", sys.argv[1]).lower()); print(len(n), hashlib.sha256(n.encode()).hexdigest())' "the passage"
python3 -I scripts/verify_quote.py "the passage"                         # the same, and the anchors with that hash
python3 -I scripts/verify_quote.py --text work.txt --work 10.1234/abcd   # every anchor of a work, looked for in your text
```

`verify_quote.py` (standard library) reads the graph (`--graph`, a path or a URL; by default
the public build) and, with `--text` and `--work` (a DOI, an OpenAlex id or the IRI of the
work), slides a window of each anchor's length over your normalised text: the window whose
hash is the anchor's is the quotation, found without knowing it. A passage that your
extraction splits differently (a footnote or a figure caption in the middle) is not found; the
others are, whatever the layout.

## The SPARQL endpoint in the browser, and Sparklis

`sparklis/` is Sparklis (https://github.com/sebferre/sparklis, Apache 2.0), vendored at commit
`8a2f573` (2025-06-20): see `sparklis/VENDOR.txt` for the files, their checksums and the
changes made to `osparklis.html`; `sparklis/observatory.js` fixes the endpoint and the
settings, `sparklis/observatory.css` hides the endpoint menu, the configuration and the YASGUI
tab, and the footer says "Served with Sparklis". Sparklis is a client of a SPARQL endpoint; the endpoint is
in the browser too:

- `sw.js`, a module service worker whose scope is the site, answers the requests to `./sparql`
  (SPARQL 1.1 Protocol: `GET ?query=`, `POST` form-encoded or `application/sparql-query`) by
  running the query with Oxigraph (it imports `kg-worker.js`, which loads `data/kg.ttl.gz`
  once). SELECT and ASK give SPARQL JSON, XML, CSV or TSV by the `Accept` header; CONSTRUCT and
  DESCRIBE give Turtle, N-Triples or RDF/XML; updates are refused (403). Sparklis sends
  `POST` with `Accept: application/sparql-results+xml` and reads `responseXML`. Every other
  request goes to the network; nothing is cached.
- `#/sparklis` registers the service worker, waits until it controls the page, then opens
  `sparklis/osparklis.html?endpoint=<site>/sparql&proxy_url=&proxy=false&logging=false&short-permalink=false`
  (no third-party proxy, no logging, no URL shortener; entity and class labels from
  `rdfs:label`). The Sparklis page (`sparklis/endpoint.js`) asks the worker to load the graph
  early and keeps it alive while it is open.
- Without a controlling service worker (a browser without module service workers, a private
  window, a forced reload), `sparklis/endpoint.js` answers the same requests in the page: it
  replaces `XMLHttpRequest` for that one URL and runs the queries in `kg-worker.js`.

A service worker needs a secure context: https, or `http://127.0.0.1` / `localhost`.

## Files

`kg-model.drawio` and `kg-model.svg`: the figure of the data model in the vocabulary page; the
`.drawio` is the figure of the resource paper (`article/eswc-resource/figures/kg-model.drawio`)
with the code lists of vocabulary 1.1 (`slr:code`, the concepts of a work), and the `.svg` its
export (`make figure`: draw.io to PDF, then `pdftocairo -svg`, text as outlines).

`index.html`, `style.css`, `app.js` (views and routing), `examples.js` (SPARQL examples),
`kg-worker.js` (Oxigraph, as a worker and as a module of `sw.js`), `sw.js` (the endpoint),
`sparklis/` (Sparklis and `endpoint.js`). Vanilla JavaScript, no build step, no dependency
other than Oxigraph (and, in the Sparklis page, the CDN libraries Sparklis loads).

## Tests (2026-11-14)

Served with `python3 -m http.server 8795`, in headless Chromium (Playwright, `~/.venvs/grr`):
the bar stays at the top while the facets and the results scroll apart; the 171 key figures
recomputed in the browser equal the values of `figures.json`; the glossary anchors and the
tooltips; a work page with its answers from the graph; the SPARQL examples; Sparklis lists the
classes of the graph and runs a query through the service worker, and through
`sparklis/endpoint.js` with service workers blocked; the endpoint answers GET and POST in JSON,
CSV and Turtle and refuses updates; no horizontal scroll at 390 px. Then the same on the public
build. Firefox was not tested (no Playwright Firefox on this machine). 2026-11-15, on the public
build served by `deploy/serve.py`: a coding and its anchors in Turtle, N-Triples and JSON-LD (no
quoted text); `verify_quote.py` finds every anchor of a work in the observatory's text, in the
same text reflowed and shifted, and in an OpenAlex abstract; the work page lists the anchors
(none of the quotations), the private build still shows the quotations; the venue facet, its
tooltips and glossary entry; no horizontal scroll at 390 px.

## The public version and its deployment

`make public` writes `build/public/`: the application, `sw.js` and `sparklis/`, and the data
built by `scripts/build_kg.py --public`, which leaves out the quotations of the works and keeps
their anchors (`data/meta.json` says so, and the work pages show the anchors and a note). `make deploy` sends it to
ci.mines-stetienne.fr (see the `Makefile` and `deploy/`). Its regular update:
`../observatory/README.md`.

`deploy/` here is the source of the deployment: `make deploy` sends it to ci, and
`scripts/export_resource.py` copies it into the release (`../sosa-ssn-observatory/explorer/deploy/`,
which is not edited by hand).

### Project name of the container

`deploy/compose.yaml` names its project `sosa-ssn-observatory`. Without a name, compose took
the folder's, `deploy`, which three other deployments of ci share (deck-presenter,
ldpy-user-study, vocab-ssn-slr): a `docker compose down --remove-orphans` or `up
--remove-orphans` in any of them stopped the others as orphans, and they shared the network
`deploy_default`.

**Once, on ci** (still to be done by Maxime): the container made under the old project name
holds the name `sosa-ssn-observatory`, so the first `make deploy` with the new `compose.yaml`
copies the file but fails to create the container (a name conflict; the old container keeps
serving, so the health check passes). After that `make deploy`, in one SSH session:

```sh
sudo docker stop sosa-ssn-observatory && sudo docker rm sosa-ssn-observatory
cd /var/www/sosa-ssn-observatory/deploy && sudo docker compose up -d
curl -s http://127.0.0.1:8115/healthz                                      # ok
```

The container is made again under the project `sosa-ssn-observatory`, with the same image, bind
and port. Never `docker compose down` nor `--remove-orphans` in the old folder before all four
deployments are moved: the network `deploy_default` can go (`sudo docker network rm
deploy_default`) once nothing uses it.
