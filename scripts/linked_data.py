#!/usr/bin/env python3
"""The linked data of the SOSA/SSN Usage Observatory, in its public build.

    ~/.venvs/sosa-article/bin/python -I scripts/linked_data.py explorer/build/public

From the graph of the build (DIR/data/kg.ttl.gz, scripts/build_kg.py --public), writes:

- DIR/data/kg.nt: the graph in N-Triples, its lines sorted, so that the triples of a subject
  follow one another; blank nodes are labelled in the order they are reached (_:b0, _:b1…), so
  that the file does not change from one build to the next when the graph does not. The server
  (explorer/deploy/serve.py) indexes it by subject at start-up and answers each IRI of kg/ with
  its triples; it is also a download.
- DIR/vocab.ttl, vocab.rdf, vocab.jsonld, vocab.nt: the vocabulary slr: alone, the ontology
  <https://w3id.org/sosa-ssn-observatory/vocab> (its header, every subject of the namespace
  vocab#, its creator, and the blank nodes they reach), which serve.py gives at /vocab by content
  negotiation;
- DIR/vocab.html: its documentation, made by pyLODE (OntPub profile) with the figure of the data
  model of the graph near the top (explorer/kg-model.svg, copied next to it: an export of
  explorer/kg-model.drawio, the figure of the resource paper with the code lists of vocabulary
  1.1), a section on the named individuals (questions, engagement levels), a section "Code
  lists" (every SKOS concept scheme with its concepts, in the order of meta.json `code_lists`),
  each term's, scheme's and concept's anchor its local name (so that
  vocab#about lands on slr:about), in the colours and fonts of the explorer (style.css and
  vocab.css of explorer/, inlined in place of pyLODE's stylesheet), with the menu bar of the
  observatory, and a section "Competency questions": each question of explorer/competency/*.rq,
  its count on the public graph (results/competency-questions.json, scripts/competency_questions.py,
  which must have run on the same graph: the script stops otherwise), its query, and a link that
  runs it in the explorer's SPARQL page.

rdflib and pyLODE (the venv ~/.venvs/sosa-article); the graph is the observatory's own.
"""
import argparse
import collections
import gzip
import html
import json
import pathlib
import re
import shutil
import sys
import urllib.parse

import rdflib
from rdflib import BNode, Literal, URIRef
from rdflib.namespace import OWL, RDF

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXPLORER = ROOT / "explorer"
CQ_JSON = ROOT / "results/competency-questions.json"
NAV = [("./#/", "Overview"), ("./#/works", "Works"), ("./#/figures", "Key figures"), ("./#/terms", "Terms"),
       ("./#/methodology", "Methodology"), ("./#/sparql", "SPARQL"), ("vocab.html", "Vocabulary")]
# the figure of the data model (explorer/kg-model.svg, from explorer/kg-model.drawio), copied next to vocab.html
FIGURE = "kg-model.svg"
SKOS = rdflib.Namespace("http://www.w3.org/2004/02/skos/core#")
# the classes of other vocabularies the vocabulary refers to (domains, ranges, superclasses,
# types) are declared in it, with an English label (OOPS! P34, untyped class; P08, missing
# annotations); not those of RDF, RDFS, OWL, XSD
REFERS = (rdflib.RDFS.domain, rdflib.RDFS.range, rdflib.RDFS.subClassOf, RDF.type)
EXTERNAL = {"http://purl.org/spar/fabio/Expression": "expression (FaBiO): a work",
            "http://purl.org/spar/cito/Citation": "citation (CiTO)",
            "http://www.w3.org/ns/oa#SpecificResource": "specific resource (Web Annotation)",
            "http://www.w3.org/ns/prov#Entity": "entity (PROV-O)",
            "http://www.w3.org/ns/prov#SoftwareAgent": "software agent (PROV-O)",
            "http://www.w3.org/2004/02/skos/core#Concept": "concept (SKOS)",
            "http://www.w3.org/2004/02/skos/core#ConceptScheme": "concept scheme (SKOS)",
            "http://xmlns.com/foaf/0.1/Person": "person (FOAF)",
            "http://xmlns.com/foaf/0.1/Organization": "organization (FOAF)"}
BUILTIN = ("http://www.w3.org/2001/XMLSchema#", "http://www.w3.org/2000/01/rdf-schema#",
           "http://www.w3.org/1999/02/22-rdf-syntax-ns#", "http://www.w3.org/2002/07/owl#")


def ntriples(g):
    """The lines of g in N-Triples, sorted (a subject's triples together), blank nodes relabelled
    in the order they are reached from the named subjects."""
    raw = g.serialize(format="nt", encoding="utf-8").decode("utf-8")
    by_subject = collections.defaultdict(list)
    for line in raw.splitlines():
        if line.strip():
            s = line.split(" ", 1)[0]
            by_subject[s].append(line)
    label = {}

    def obj(line):
        s = line.split(" ", 1)[0]
        rest = line[len(s) + 1:]
        p = rest.split(" ", 1)[0]
        return s, p, rest[len(p) + 1:-2]

    def reach(b):
        if b in label:
            return
        label[b] = f"_:b{len(label)}"
        for line in sorted(by_subject.get(b, [])):
            o = obj(line)[2]
            if o.startswith("_:"):
                reach(o)
    for s in sorted(k for k in by_subject if not k.startswith("_:")):
        for line in sorted(by_subject[s]):
            o = obj(line)[2]
            if o.startswith("_:"):
                reach(o)
    for b in sorted(k for k in by_subject if k.startswith("_:")):   # unreachable ones, if any
        reach(b)
    out = []
    for s, lines in by_subject.items():
        for line in lines:
            s_, p, o = obj(line)
            out.append(f"{label.get(s_, s_)} {p} {label.get(o, o)} .")
    return sorted(out)


def vocabulary(g, vocab):
    """The ontology alone: its header, the subjects of its namespace (terms, questions, code
    lists and their concepts), its creators and their organisations, and the blank nodes they
    reach; and the classes of other vocabularies its terms refer to (domains, ranges,
    superclasses), declared as classes."""
    o = URIRef(vocab)
    creators = set(g.objects(o, rdflib.DCTERMS.creator))
    roots = {o} | creators | {x for c in creators for x in g.objects(c, URIRef("https://schema.org/affiliation"))}
    roots |= {s for s in g.subjects() if isinstance(s, URIRef) and str(s).startswith(vocab + "#")}
    v = rdflib.Graph(bind_namespaces="none")   # only the prefixes of the graph, bound by main()
    todo, seen = list(roots), set()
    while todo:
        s = todo.pop()
        if s in seen:
            continue
        seen.add(s)
        for p, x in g.predicate_objects(s):
            v.add((s, p, x))
            if isinstance(x, BNode):
                todo.append(x)
    for x in {x for p in REFERS for x in v.objects(None, p)}:
        if isinstance(x, URIRef) and not str(x).startswith(vocab) and not str(x).startswith(BUILTIN):
            v.add((x, RDF.type, OWL.Class))   # not its label in the graph, which is for browsing
            label = EXTERNAL.get(str(x))
            if label:
                v.add((x, rdflib.RDFS.label, rdflib.Literal(label, lang="en")))
                v.add((x, rdflib.RDFS.comment, rdflib.Literal(
                    f"A class of {label.split('(')[1].split(')')[0]}, declared here because this vocabulary refers to it.",
                    lang="en")))
            else:
                print(f"linked_data.py: no label for the class {x} the vocabulary refers to", file=sys.stderr)
    return v


def code_lists_section(v, meta):
    """The HTML of the code lists: each SKOS concept scheme of the vocabulary, the questions
    that use it, and its concepts (notation, IRI, label, definition), in the order of the
    codebooks (meta.json `code_lists`); each scheme and concept anchored by its local name."""
    ns = meta["vocab"] + "#"
    loc = lambda u: str(u)[len(ns):]   # noqa: E731
    one = lambda s, p: next(iter(v.objects(s, p)), "")   # noqa: E731
    order = meta.get("code_lists") or [{"scheme": str(s), "concepts": sorted(str(c) for c in v.objects(s, SKOS.hasTopConcept))}
                                        for s in sorted(v.subjects(RDF.type, SKOS.ConceptScheme))]
    n = sum(len(x["concepts"]) for x in order)
    parts = [f'''<div class="section" id="code-lists">
<h2>Code lists</h2>
<p>Every closed value of the codes is a SKOS concept (<code>skos:Concept</code>) of the
<code>slr:</code> namespace, in one concept scheme (<code>skos:ConceptScheme</code>) per question of the
codebooks or per family of codes found by script: {len(order)} code lists, {n:,} concepts. A coding points to the
concepts of its answer with <code>slr:code</code> and keeps its values as literals (<code>slr:value</code>,
the concept's <code>skos:notation</code>); a question points to its code list with <code>slr:codeList</code>;
<code>slr:stratum</code>, <code>slr:nameClass</code>, <code>slr:simpleResultForm</code>, <code>slr:basis</code>,
<code>slr:seedRole</code>, <code>slr:artefactKind</code> and <code>slr:duplicateRule</code> point to concepts.
The definitions are those of the codebooks (<code>protocol/codebook.toml</code>,
<code>protocol/patterns-codebook.toml</code>) and of the scripts that find the codes; the
<a href="./#/methodology">methodology</a> page of the observatory gives the same glossary.</p>''']
    for x in order:
        s = URIRef(x["scheme"])
        qs = sorted(v.subjects(URIRef(ns + "codeList"), s))
        used = ", ".join(f'<a href="#{html.escape(loc(q))}"><code>slr:{html.escape(loc(q))}</code></a>' for q in qs)
        def row(c):
            c = URIRef(c)
            note, label = str(one(c, SKOS.notation)), str(one(c, SKOS.prefLabel))
            head = f"<strong>{html.escape(label)}.</strong> " if label != note else ""   # the label, when it says more
            return (f'<tr id="{html.escape(loc(c))}"><td><code>{html.escape(note)}</code></td>'
                    f'<td><code>slr:{html.escape(loc(c))}</code></td><td>{head}{html.escape(str(one(c, SKOS.definition)))}</td></tr>')
        rows = "".join(row(c) for c in x["concepts"])
        parts.append(f'''<div class="entity codelist" id="{html.escape(loc(s))}">
<h3>{html.escape(str(one(s, SKOS.prefLabel)))} <sup class="sup-cs" title="SKOS concept scheme">cs</sup></h3>
<table><tr><th>IRI</th><td><code>{html.escape(str(s))}</code></td></tr>
<tr><th>Definition</th><td>{html.escape(str(one(s, SKOS.definition)))}</td></tr>
<tr><th>Source</th><td><code>{html.escape(str(one(s, rdflib.DCTERMS.source)))}</code></td></tr>
{f"<tr><th>Code list of</th><td>{used}</td></tr>" if used else ""}</table>
<div class="table-wrap"><table class="concepts"><thead><tr><th>Notation</th><th>Concept</th><th>Definition</th></tr></thead>
<tbody>{rows}</tbody></table></div>
</div>''')
    parts.append("</div>")
    return "\n".join(parts), order


def cq_section(cq, meta, site_prefix="./"):
    """The HTML of the competency questions."""
    d = cq["data"]
    parts = [f'''<div class="section" id="competency-questions">
<h2>Competency questions</h2>
<p>Questions the observatory answers with this vocabulary and its knowledge graph. Each is a SPARQL
query (<code>explorer/competency/</code> of the code, and below), run on the public graph of
{html.escape(d["date"] or "")} ({d["triples"]:,} triples, {d["works"]:,} works) by
<code>scripts/competency_questions.py</code> ({html.escape(cq["engine"])}): the count is the number of
distinct works in its answer. The codes are those of a language model, agents and scripts, not human
decisions; they come with a targeted human validation (see the <a href="{site_prefix}#/methodology">methodology</a>). Each query runs in your
browser in the <a href="{site_prefix}#/sparql">SPARQL page</a> of the observatory.</p>''']
    for i, q in enumerate(cq["questions"], 1):
        text = (ROOT / q["query"]).read_text(encoding="utf-8")
        run = f'{site_prefix}#/sparql?query={urllib.parse.quote(text, safe="")}'
        rows = "".join(f'<tr><td>{html.escape(k)}</td><td class="num">{n:,}</td></tr>' for k, n in q["groups"].items())
        by = " and ".join(q["group_by"]) or "value"
        parts.append(f'''<div class="entity cq" id="{html.escape(q["id"])}">
<h3>{html.escape(q["id"].upper())}. {html.escape(q["question"])}</h3>
<p class="count"><strong>{q["count"]:,}</strong> works ({q["rows"]:,} rows in the answer).</p>
{f'<details><summary>Works by {html.escape(by)} ({len(q["groups"])} values)</summary><table><thead><tr><th>{html.escape(by)}</th><th>works</th></tr></thead><tbody>{rows}</tbody></table></details>' if rows else ""}
<details><summary>The query</summary><pre><code>{html.escape(text)}</code></pre></details>
<p><a href="{html.escape(run)}">Run it in the observatory</a> · <a href="{html.escape(site_prefix + q["query"].removeprefix("explorer/"))}">{html.escape(pathlib.Path(q["query"]).name)}</a></p>
</div>''')
    parts.append("</div>")
    return "\n".join(parts)


def documentation(v, meta, cq):
    """vocab.html: pyLODE, restyled, with the menu bar of the observatory and the competency
    questions."""
    import logging
    logging.disable(logging.INFO)
    from pylode.profiles.ontpub import OntPub
    from pylode.rdf_elements import CLASS_PROPS
    from pylode.utils import section_html
    from pylode.version import __version__ as pylode_version

    class Page(OntPub):
        def _make_main_sections(self):
            super()._make_main_sections()
            if (None, RDF.type, OWL.NamedIndividual) in self.ont:
                with self.content:
                    section_html("Named Individuals", self.ont, self.back_onts, self.ns, OWL.NamedIndividual,
                                 CLASS_PROPS, self.toc, "named_individuals", self.fids, self.props_labeled).render()

    ns = meta["vocab"] + "#"
    # pyLODE documents the ontology, its terms and its named individuals; the code lists have a
    # section of their own (it would take a concept scheme for a second ontology), and the
    # classes of other vocabularies, declared for OOPS!, are not terms of this one
    doc = rdflib.Graph(bind_namespaces="none")
    for pfx, uri in v.namespaces():
        doc.bind(pfx, uri)
    lists = set(v.subjects(RDF.type, SKOS.ConceptScheme)) | \
        (set(v.subjects(RDF.type, SKOS.Concept)) - set(v.subjects(RDF.type, OWL.NamedIndividual)))
    external = {s for s in v.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef) and not str(s).startswith(ns)}
    for t in v:
        if t[0] in lists or t[0] in external:
            continue
        doc.add(t)
    page = Page(doc)
    for s in set(v.subjects()):   # anchors: the local names of the terms
        if isinstance(s, URIRef) and str(s).startswith(ns):
            page.fids[str(s)] = str(s)[len(ns):]
    out = page.make_html()
    css = (EXPLORER / "style.css").read_text(encoding="utf-8") + "\n" + (EXPLORER / "vocab.css").read_text(encoding="utf-8")
    out, n = re.subn(r"<style>.*?</style>", lambda m: "<style>\n" + css + "\n</style>", out, count=1, flags=re.S)
    assert n == 1, "pyLODE's stylesheet not found"
    head = ('<meta name="color-scheme" content="light dark">\n'
            '<meta name="description" content="The vocabulary of the knowledge graph of the SOSA/SSN Usage Observatory: '
            'classes, properties, named individuals, and competency questions.">\n'
            f'<link rel="alternate" type="text/turtle" href="vocab.ttl">\n'
            f'<link rel="alternate" type="application/rdf+xml" href="vocab.rdf">\n'
            f'<link rel="alternate" type="application/ld+json" href="vocab.jsonld">\n'
            f'<link rel="alternate" type="application/n-triples" href="vocab.nt">\n</head>')
    out = out.replace("</head>", head, 1)
    nav = "".join(f'<a href="{h}"{" class=\"on\" aria-current=\"page\"" if t == "Vocabulary" else ""}>{t}</a>' for h, t in NAV)
    bar = (f'<body>\n<a class="skip" href="#content">Skip to content</a>\n<header class="top">\n'
           f'  <p class="brand"><a href="./">SOSA/SSN Usage Observatory</a></p>\n'
           f'  <nav aria-label="Views">{nav}</nav>\n</header>')
    out = out.replace("<body>", bar, 1)
    files = " · ".join(f'<a href="vocab.{e}">{n}</a>' for e, n in
                       (("ttl", "Turtle"), ("rdf", "RDF/XML"), ("jsonld", "JSON-LD"), ("nt", "N-Triples")))
    intro = (f'<p class="note">The vocabulary <code>slr:</code> of the <a href="./">SOSA/SSN Usage Observatory</a>, '
             f'version {html.escape(meta["vocab_version"])}: {files}. Its IRI, '
             f'<code>{html.escape(meta["vocab"])}</code>, gives this page or the RDF by content negotiation; '
             f'the resources of the graph are under <code>{html.escape(meta["base"])}</code>. '
             f'Data and code: <a href="https://doi.org/10.5281/zenodo.24223888">10.5281/zenodo.24223888</a>.</p>')
    figure = (f'<figure class="model" id="data-model"><a href="{FIGURE}"><img src="{FIGURE}" width="615" '
              'alt="The data model of the knowledge graph: a code (slr:Coding or slr:PatternCoding) is about a work '
              '(fabio:Expression), answers a question, gives its values as literals (slr:value) and as SKOS concepts '
              '(slr:code), and is attributed to a software agent; the work cites the seeds, uses SOSA/SSN terms, publishes '
              'artefacts, has authors, a publisher and a venue, and points to concepts for its stratum, name classes and '
              'simple-result forms; its citation of SOSA/SSN is a cito:Citation with an engagement level."></a>'
              '<figcaption>The data model of the knowledge graph, drawn with the Ontology Design Template: classes in '
              'filled boxes, instances above their class, resources and literals in outlined boxes; dashed arrows are object '
              'properties, dotted arrows datatype properties. The <a href="#code-lists">code lists</a> are SKOS concept '
              'schemes.</figcaption></figure>')
    out, n = re.subn(r'(<div class="section" id="metadata">\s*<h1>.*?</h1>)', lambda m: m.group(1) + "\n" + intro + "\n" + figure,
                     out, count=1, flags=re.S)
    assert n == 1, "pyLODE's metadata section not found"
    if cq:
        out, n = re.subn(r'(<div class="section" id="classes">)', lambda m: cq_section(cq, meta) + "\n" + m.group(1), out, count=1)
        assert n == 1, "pyLODE's classes section not found"
    toc_cq = ('<li><h4><a href="#competency-questions">Competency questions</a></h4><ul class="second">'
              + "".join(f'<li><a href="#{q["id"]}">{q["id"].upper()}</a></li>' for q in cq["questions"]) + "</ul></li>") if cq else ""
    ind = page.toc.get("named_individuals") or []
    toc_ni = ('<li><h4><a href="#named_individuals">Named Individuals</a></h4><ul class="second">'
              + "".join(f'<li><a href="{html.escape(h)}">{html.escape(str(t[0] if isinstance(t, list) else t))}</a></li>' for h, t in ind)
              + "</ul></li>") if ind else ""
    out, n = re.subn(r'(<a href="#metadata">Metadata</a>\s*</h4>\s*</li>)', lambda m: m.group(1) + toc_cq, out, count=1)
    assert n == 1, "pyLODE's table of contents not found"
    lists, order = code_lists_section(v, meta)
    toc_cl = ('<li><h4><a href="#code-lists">Code lists</a></h4><ul class="second">'
              + "".join(f'<li><a href="#{html.escape(x["scheme"].rsplit("#", 1)[1])}">'
                        f'{html.escape(str(next(iter(v.objects(URIRef(x["scheme"]), SKOS.prefLabel)), "")))}</a></li>'
                        for x in order) + "</ul></li>") if order else ""
    out, n = re.subn(r'(<li>\s*<h4>\s*<a href="#namespaces">)', lambda m: toc_ni + toc_cl + m.group(1), out, count=1)
    assert n == 1, "pyLODE's table of contents (namespaces) not found"
    if order:
        out, n = re.subn(r'(<div[^>]*\bid="namespaces"[^>]*>)', lambda m: lists + "\n" + m.group(1), out, count=1)
        assert n == 1, "pyLODE's namespaces section not found"
    foot = (f'<footer class="site"><p>Documentation generated by <a href="https://github.com/rdflib/pyLODE">pyLODE</a> '
            f'{html.escape(pylode_version)} (OntPub profile) from the vocabulary of the data of '
            f'{html.escape(meta["date"])}. Licence <a rel="license" href="{html.escape(meta["license"])}">'
            f'{html.escape(meta["license_name"])}</a>.</p></footer>\n</body>')
    out = out.replace("</body>", foot, 1)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("build", help="the public build (explorer/build/public)")
    a = ap.parse_args(argv)
    build = pathlib.Path(a.build).resolve()
    meta = json.loads((build / "data/meta.json").read_text(encoding="utf-8"))
    g = rdflib.Graph()
    with gzip.open(build / "data/kg.ttl.gz", "rt", encoding="utf-8") as f:
        g.parse(data=f.read(), format="turtle")
    lines = ntriples(g)
    (build / "data/kg.nt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"data/kg.nt: {len(lines):,} triples")

    v = vocabulary(g, meta["vocab"])
    for p, ns in meta["prefixes"].items():
        if any(str(t).startswith(ns) for tr in v for t in tr):
            v.bind(p, ns, replace=True)
    v.serialize(build / "vocab.ttl", format="turtle", encoding="utf-8")
    v.serialize(build / "vocab.rdf", format="xml", encoding="utf-8")   # pretty-xml drops triples of the owl:unionOf lists
    ctx = {p: str(ns) for p, ns in v.namespaces() if p}
    v.serialize(build / "vocab.jsonld", format="json-ld", context=ctx, auto_compact=True, indent=1, encoding="utf-8")
    (build / "vocab.nt").write_text("\n".join(ntriples(v)) + "\n", encoding="utf-8")
    print(f"vocab.ttl, .rdf, .jsonld, .nt: {len(v)} triples")

    cq = json.loads(CQ_JSON.read_text(encoding="utf-8")) if CQ_JSON.exists() else None
    if cq and cq["data"]["triples"] != len(g):
        raise SystemExit(f"{CQ_JSON.relative_to(ROOT)} was computed on another graph ({cq['data']['triples']:,} "
                         f"triples, not {len(g):,}): run scripts/competency_questions.py first")
    if not cq:
        print(f"no {CQ_JSON.relative_to(ROOT)}: the page has no competency questions", file=sys.stderr)
    (build / "vocab.html").write_text(documentation(v, meta, cq), encoding="utf-8")
    shutil.copyfile(EXPLORER / FIGURE, build / FIGURE)
    print("vocab.html" + (f": {len(cq['questions'])} competency questions" if cq else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
