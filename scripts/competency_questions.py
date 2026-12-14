#!/usr/bin/env python3
"""The competency questions of the SOSA/SSN Usage Observatory, answered on its public graph.

    ~/.venvs/sosa-article/bin/python -I scripts/competency_questions.py
    ~/.venvs/sosa-article/bin/python -I scripts/competency_questions.py --graph DIR/data/kg.ttl.gz

Each question is a SPARQL query of explorer/competency/*.rq, whose first comment lines give
the question (`# question: …`) and the variables that break its answer down (`# group: …`).
Every query lists works (a variable ?work): the answer count is the number of distinct works,
and each group the number of distinct works with that value. The queries are the ones the
explorer runs (the vocabulary page links each to its SPARQL page) and the ones the vocabulary
documentation shows (scripts/linked_data.py).

Writes results/competency-questions.json: the date and size of the graph (`data`: its triples,
as rdflib parses them, its works and date from meta.json next to it), and per question its id
(the file name up to the first '-'), question, query path, count, number of result rows and
groups; `macros` (with `macro_prefix` "cq", read by scripts/article_macros.py as \\slr{cq-<key>})
gives the figures as strings for the papers: `<id>-count`, `<id>-file`, `questions`, `triples`,
`date`, and `load-seconds`, the time to load the graph in a browser, when
results/kg-browser-load.json (scripts/browser_load_time.py) was measured on the same graph
(it is then also in `data.browser_load`). By default the graph is the public build
of the explorer (`make -C explorer public`), the one that is published. rdflib (the venv
~/.venvs/sosa-article).
"""
import argparse
import collections
import datetime as _dt
import gzip
import json
import pathlib
import re
import sys

import rdflib

ROOT = pathlib.Path(__file__).resolve().parent.parent
QUERIES = ROOT / "explorer/competency"
OUT = ROOT / "results/competency-questions.json"
GRAPH = ROOT / "explorer/build/public/data/kg.ttl.gz"


def read_query(path):
    """(question, [group variables], text) of a .rq file."""
    text = path.read_text(encoding="utf-8")
    head = dict(re.findall(r"^# (question|group):\s*(.+?)\s*$", text, flags=re.M))
    if "question" not in head:
        raise SystemExit(f"{path}: no '# question:' line")
    return head["question"], head.get("group", "").split(), text


def rel(p):
    p = pathlib.Path(p).resolve()
    return str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--graph", default=str(GRAPH), help="the graph (Turtle, gzip): by default the public build")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    graph = pathlib.Path(a.graph)
    meta = json.loads((graph.parent / "meta.json").read_text(encoding="utf-8"))
    g = rdflib.Graph()
    with gzip.open(graph, "rt", encoding="utf-8") as f:
        g.parse(data=f.read(), format="turtle")
    questions = []
    for path in sorted(QUERIES.glob("cq*.rq"), key=lambda p: int(re.match(r"cq(\d+)", p.name).group(1))):
        question, group, text = read_query(path)
        res = g.query(text)
        names = [str(v) for v in res.vars]
        if "work" not in names:
            raise SystemExit(f"{path}: the query must select ?work")
        works, groups, rows = set(), collections.defaultdict(set), 0
        for row in res:
            b = dict(zip(names, row))
            rows += 1
            works.add(str(b["work"]))
            if group:
                key = " / ".join(str(b.get(v)) if b.get(v) is not None else "(none)" for v in group)
                groups[key].add(str(b["work"]))
        qid = path.name.split("-", 1)[0]
        questions.append({
            "id": qid, "question": question, "query": rel(path), "count": len(works), "count_of": "works",
            "rows": rows, "group_by": group,
            "groups": {k: len(v) for k, v in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))},
        })
        print(f"{qid}: {len(works)} works, {rows} rows")
    data = {"graph": rel(graph), "date": meta.get("date"), "generated": meta.get("generated"),
            "triples": len(g), "works": meta.get("works"), "quotations": meta.get("quotations")}
    # the figures for the papers (scripts/article_macros.py prints them as \\slr{cq-<key>})
    macros = {"questions": str(len(questions)), "triples": f"{len(g):,}", "date": data["date"] or ""}
    for q in questions:
        macros[f"{q['id']}-count"] = f"{q['count']:,}"
        macros[f"{q['id']}-file"] = q["query"].replace("_", "\\_")
    load = ROOT / "results/kg-browser-load.json"   # scripts/browser_load_time.py, on the same graph
    if load.exists():
        bl = json.loads(load.read_text(encoding="utf-8"))
        if bl.get("triples") == len(g):
            data["browser_load"] = {k: bl[k] for k in ("seconds", "parse_seconds", "runs", "browser", "date") if k in bl}
            macros["load-seconds"] = f"{bl['seconds']:.1f}"
        else:
            print(f"{rel(load)}: measured on another graph ({bl.get('triples')} triples): left out", file=sys.stderr)
    out = {"generated_by": "slr/scripts/competency_questions.py",
           "generated": _dt.datetime.now().isoformat(timespec="minutes"),
           "engine": f"rdflib {rdflib.__version__}", "data": data, "questions": questions,
           "macro_prefix": "cq", "macros": macros}
    pathlib.Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{rel(a.out)}: {len(questions)} questions on {len(g):,} triples ({data['date']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
