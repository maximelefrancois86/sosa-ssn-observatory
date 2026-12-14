#!/usr/bin/env python3
"""Duplicate resolution over every record the review handles: one work, one kept record.

    python3 -I scripts/dedupe.py      # corpus/duplicate-of.csv, results/duplicates.md and .json

The records: the OpenAlex candidates (strata A to C, `strata.load_corpus`), the works of
stratum D (corpus/stratum-d-candidates.jsonl.gz), the citing papers of the last Semantic
Scholar harvest (raw/*-s2-cites-*.jsonl.gz) and the Semantic Scholar metadata of the items
no harvest describes (raw/*-s2-metadata.jsonl.gz), and the full texts read
(screening/items.jsonl). Identifiers: `openalex:W…` for an OpenAlex record, `s2:N` for a
Semantic Scholar record (N its corpus id); an item `s2orc:N` is the full text of the record
`s2:N` (the S2ORC corpus id is the Semantic Scholar corpus id), an item `openalex:W…` the
full text of that OpenAlex record.

Two steps.

1. **Aliases**: the same record in two indexes, not a duplicate. A Semantic Scholar record is
   the OpenAlex record with the same DOI, or, when it has no DOI matching, the OpenAlex record
   whose DOI is the arXiv DOI (10.48550/arXiv.<id>) of its arXiv identifier. The S2ORC full
   text of such a record is then a full text of the OpenAlex work.
2. **Duplicates**: distinct records of one work (an alias group counts as one record):
   - `doi`: equal DOIs (two OpenAlex records with one DOI);
   - `arxiv`: a Semantic Scholar record gives both the published DOI and the arXiv
     identifier, and each is a distinct OpenAlex record (the preprint and its published
     version);
   - `title`: equal normalised titles (accents, case and punctuation removed; titles of
     fewer than four words are left alone) and years one apart at most (a record without a
     year is taken at its title, unless the dated records of that title are more than a year
     apart); a title that is the name of a venue (a metadata error) is
     left alone, and two records whose author lists share no name are not merged;
   - `preprint`: equal normalised titles, one record under a preprint DOI (arXiv 10.48550,
     SSRN 10.2139, Preprints.org 10.20944, TechRxiv 10.36227, Authorea 10.22541, Research
     Square 10.21203, OSF 10.31219, bioRxiv/medRxiv 10.1101, ChemRxiv 10.26434, EarthArXiv
     10.31223, PsyArXiv 10.31234, SocArXiv 10.31235), an arXiv
     identifier only, or of type preprint, and years three apart at most (a preprint can
     precede its publication by more than a year); a title of two or three words counts
     only here, and only when the two records share an author.

In each cluster the record kept is the one protocol section 4 names: the most complete
published version (a journal article before a conference paper, before a chapter, a thesis,
a report, a preprint; a record under a preprint DOI is a preprint whatever its type; the
types of Semantic Scholar are not trusted, so a record only Semantic Scholar has comes after
the published types of OpenAlex, before a preprint); then
the one whose full text is held; then the OpenAlex record; then the one with a DOI; then the
most cited. The others are linked to it, nothing is deleted. The kept record takes the union
of the seeds the records of its cluster cite (OpenAlex seeds for an OpenAlex record,
Semantic Scholar seeds for a record only Semantic Scholar has; an alias adds none, as the
strata are those of OpenAlex), so its stratum can change: counted. For the codes, the
analyses take one coding per work (`strata.representative`): a coding from the full text
before one from the abstract, then the coding of the kept record, then that of the record
nearest it in the order above.

`corpus/duplicate-of.csv`: one line per record of a cluster or alias group (`id`, `kept`,
`rule`: kept, alias-doi, alias-arxiv, doi, arxiv, title or preprint; `duplicate` = yes for
a distinct record of the work, no for an alias), with the stratum of the record alone, and
the stratum and seeds of the merged work. `strata.duplicate_of()` and `strata.canonical()` read it; every
analysis counts works through them. Standard library only.
"""
import collections
import csv
import gzip
import json
import re
import sys
import unicodedata
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from strata import ROOT, load_corpus, load_seeds, stratum  # noqa: E402

RANK = {"article": 0, "review": 0, "data-paper": 0, "conference-paper": 1, "conference-abstract": 1,
        "book-chapter": 2, "book": 2, "dissertation": 3, "report": 4, "preprint": 5}
S2_TYPE = {"JournalArticle": "article", "Review": "review", "Conference": "conference-paper",
           "BookSection": "book-chapter", "Book": "book", "Dataset": "data-paper"}
PREPRINT_PREFIXES = ("10.48550/", "10.2139/", "10.20944/", "10.36227/", "10.22541/", "10.21203/",
                     "10.31219/", "10.1101/", "10.26434/", "10.31223/", "10.31234/", "10.31235/")
RULES = ["doi", "arxiv", "title", "preprint"]  # the strongest first


def norm(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def clean_doi(d):
    d = (d or "").strip().lower()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d)


def is_preprint_doi(d):
    return clean_doi(d).startswith(PREPRINT_PREFIXES)


def name_tokens(authors):
    """The words of two letters or more of the authors' names, and each name written without
    spaces (Xiaogang / Xiao-Gang), for the title rule."""
    out = set()
    for a in authors:
        words = norm(a).split()
        out |= {t for t in words if len(t) >= 2}
        if len(words) > 1:
            out |= {j for j in ("".join(words), "".join(words[1:]), "".join(words[:-1])) if len(j) >= 4}
    return out


def table(rows, head):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


class UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.p[max(a, b)] = min(a, b)


def records():
    """{id: record} of every record, with the items that hold a full text of it."""
    R = {}
    for w in load_corpus():
        R[f"openalex:{w['openalex']}"] = {
            "id": f"openalex:{w['openalex']}", "source": "openalex", "set": "candidates",
            "doi": clean_doi(w["doi"]), "arxiv": None, "title": w["title"] or "", "year": w["year"],
            "type": w["type"], "cited": int(w["cited_by_count"] or 0), "seeds": set(w["seeds"]),
            "authors": w.get("authors") or [], "venue": w.get("venue")}
    with gzip.open(ROOT / "corpus/stratum-d-candidates.jsonl.gz", "rt", encoding="utf-8") as f:
        for w in map(json.loads, f):
            i = f"openalex:{w['openalex']}"
            if i in R:
                continue
            R[i] = {"id": i, "source": "openalex", "set": "stratum D", "doi": clean_doi(w["doi"]),
                    "arxiv": None, "title": w["title"] or "", "year": w["year"], "type": w["type"],
                    "cited": int(w.get("cited_by_count") or 0), "seeds": set(), "authors": w.get("authors") or [],
                    "venue": w.get("venue")}
    manifest = json.loads(sorted(ROOT.glob("raw/*-s2-manifest.json"))[-1].read_text(encoding="utf-8"))
    stamp = manifest["stamp"]

    def s2_record(p, seeds, what):
        ext = p.get("externalIds") or {}
        cid = ext.get("CorpusId")
        if not cid:
            return None
        i = f"s2:{int(cid)}"
        types = p.get("publicationTypes") or []
        typ = next((S2_TYPE[t] for t in types if t in S2_TYPE), "other")
        if not ext.get("DOI") and ext.get("ArXiv"):
            typ = "preprint"
        r = R.setdefault(i, {"id": i, "source": "semantic scholar", "set": what, "doi": clean_doi(ext.get("DOI")),
                             "arxiv": ext.get("ArXiv"), "title": p.get("title") or "", "year": p.get("year"),
                             "type": typ, "cited": int(p.get("citationCount") or 0), "seeds": set(),
                             "authors": [a.get("name") or "" for a in p.get("authors") or []],
                             "venue": p.get("venue") or (p.get("publicationVenue") or {}).get("name")})
        r["seeds"] |= seeds
        return r

    n_s2 = 0
    for path in sorted(ROOT.glob(f"raw/{stamp}-s2-cites-*.jsonl.gz")):
        seed = path.name[len(f"{stamp}-s2-cites-"):-len(".jsonl.gz")]
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                n_s2 += bool(s2_record(json.loads(line).get("citingPaper") or {}, {seed}, "citing papers"))
    for path in sorted(ROOT.glob("raw/*-s2-metadata.jsonl.gz")):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for p in map(json.loads, f):
                s2_record(p, set(), "metadata of items")
    items = [json.loads(line) for line in open(ROOT / "screening/items.jsonl", encoding="utf-8")]
    for it in items:
        if it["item"].startswith("s2orc:"):
            i = f"s2:{it['corpusid']}"
            r = R.setdefault(i, {"id": i, "source": "semantic scholar", "set": "items", "doi": clean_doi(it["doi"]),
                                 "arxiv": None, "title": it["title"] or "", "year": None, "type": "other",
                                 "cited": 0, "seeds": set(), "authors": []})
            if it["doi"] and not r["doi"]:
                r["doi"] = clean_doi(it["doi"])
            r.setdefault("items", []).append(it["item"])
        else:
            R[it["item"]].setdefault("items", []).append(it["item"])
    return R, items, stamp


def main():
    role = {s["key"]: s["role"] for s in load_seeds()}
    R, items, s2_stamp = records()
    for r in R.values():
        r.setdefault("items", [])
        r["preprint"] = is_preprint_doi(r["doi"]) or r["type"] == "preprint"
    oa_by_doi = collections.defaultdict(list)
    for r in R.values():
        if r["source"] == "openalex" and r["doi"]:
            oa_by_doi[r["doi"]].append(r["id"])

    # 1. aliases: a Semantic Scholar record and the OpenAlex record with its DOI (or arXiv DOI)
    alias = UF()
    alias_rule = {}
    arxiv_links = []  # (s2 id, openalex id of the arXiv record): a duplicate, unless an alias
    aliased = set()  # an OpenAlex record has one alias; a second Semantic Scholar record with
    # the same DOI is a duplicate of Semantic Scholar (rule doi)
    for r in sorted(R.values(), key=lambda r: (not r["items"], r["id"])):
        if r["source"] != "semantic scholar":
            continue
        ax = f"10.48550/arxiv.{r['arxiv'].lower()}" if r["arxiv"] else None
        target = oa_by_doi[r["doi"]][0] if r["doi"] in oa_by_doi else oa_by_doi[ax][0] if ax in oa_by_doi else None
        if target in aliased:
            continue
        aliased.add(target)
        if r["doi"] and r["doi"] in oa_by_doi:
            alias.union(r["id"], oa_by_doi[r["doi"]][0])
            alias_rule[r["id"]] = "alias-doi"
            if ax and ax in oa_by_doi and ax != r["doi"]:
                arxiv_links.append((r["id"], oa_by_doi[ax][0]))
        elif ax and ax in oa_by_doi:
            alias.union(r["id"], oa_by_doi[ax][0])
            alias_rule[r["id"]] = "alias-arxiv"
    groups = collections.defaultdict(list)
    for i in R:
        groups[alias.find(i)].append(i)

    def head(g):  # the identifier of an alias group: its OpenAlex record, if any
        ids = groups[g]
        return min(ids, key=lambda i: (not i.startswith("openalex:"), i))

    G = {}  # alias group head -> what the group says of the work
    for g, ids in groups.items():
        rs = [R[i] for i in ids]
        h = head(g)
        hr = R[h]
        G[h] = {"ids": ids, "head": h, "openalex": hr["source"] == "openalex",
                "doi": hr["doi"], "dois": {r["doi"] for r in rs if r["doi"]},
                "titles": {norm(r["title"]) for r in rs if len(norm(r["title"]).split()) >= 2},
                "year": hr["year"] or next((r["year"] for r in rs if r["year"]), None),
                "type": hr["type"], "preprint": hr["preprint"] if hr["source"] == "openalex" else any(r["preprint"] for r in rs),
                "cited": max(r["cited"] for r in rs),
                # an alias adds no seed: the seeds are those of OpenAlex for an OpenAlex record
                "seeds": set(hr["seeds"]),
                "items": [x for r in rs for x in r["items"]], "title": hr["title"],
                "names": set().union(*(name_tokens(r["authors"]) for r in rs))}
    head_of = {i: G_h for G_h, g in G.items() for i in g["ids"]}

    # 2. duplicates between alias groups
    dup = UF()
    edges = collections.defaultdict(set)  # frozenset(pair of heads) -> rules

    def link(a, b, rule):
        a, b = head_of[a], head_of[b]
        if a != b:
            dup.union(a, b)
            edges[frozenset((a, b))].add(rule)

    by_doi = collections.defaultdict(set)
    for h, g in G.items():
        for d in g["dois"]:
            by_doi[d].add(h)
    for d, hs in by_doi.items():
        hs = sorted(hs)
        for b in hs[1:]:
            link(hs[0], b, "doi")
    for s2, ax in arxiv_links:
        link(s2, ax, "arxiv")
    # a title that is the name of a venue is a metadata error, not a title
    venues = {norm(r["venue"]) for r in R.values() if r.get("venue")}
    by_title = collections.defaultdict(list)
    for h, g in G.items():
        for t in g["titles"] - venues:
            by_title[t].append(h)
    no_shared_author = 0
    for t, hs in by_title.items():
        hs = sorted(set(hs))
        # a record without a year (an S2ORC text Semantic Scholar does not date) is taken at
        # its title, unless the dated records of that title are more than a year apart (it
        # would then chain works of different years)
        dated = [G[h]["year"] for h in hs if G[h]["year"]]
        spread = max(dated) - min(dated) if dated else 0
        for x in range(len(hs)):
            for y in range(x + 1, len(hs)):
                a, b = G[hs[x]], G[hs[y]]
                if (not a["year"] or not b["year"]) and spread > 1:
                    continue
                gap = abs(a["year"] - b["year"]) if a["year"] and b["year"] else 0
                if len(t.split()) < 4:  # a short title: a preprint and its version, same authors
                    if a["names"] & b["names"] and (a["preprint"] or b["preprint"]) and gap <= 3:
                        link(hs[x], hs[y], "preprint")
                    continue
                if a["names"] and b["names"] and not a["names"] & b["names"]:
                    no_shared_author += gap <= 1 or (gap <= 3 and (a["preprint"] or b["preprint"]))
                    continue  # two works of one title by different authors
                if gap <= 1:
                    link(hs[x], hs[y], "title")
                elif gap <= 3 and (a["preprint"] or b["preprint"]):
                    link(hs[x], hs[y], "preprint")

    clusters = collections.defaultdict(list)
    for h in G:
        clusters[dup.find(h)].append(h)
    clusters = [sorted(c) for c in clusters.values() if len(c) > 1]

    def key(h):
        g = G[h]
        # the types of Semantic Scholar are not trusted (workshop papers typed as journal
        # articles): a record only Semantic Scholar has ranks after the published types of OpenAlex
        rank = 5 if g["preprint"] else RANK.get(g["type"], 6) if g["openalex"] else 4.5
        return (rank, 0 if g["items"] else 1, 0 if g["openalex"] else 1, 0 if g["doi"] else 1, -g["cited"], h)

    rows = []
    changed = collections.Counter()
    kinds = collections.Counter()  # linked records by kind
    by_rule = collections.Counter()
    pre = 0
    cl_types = collections.Counter()
    stratum_alone = {}
    for h, g in G.items():
        if g["openalex"] and R[h]["set"] == "candidates":
            stratum_alone[h] = stratum(R[h], role)
        elif g["seeds"]:
            stratum_alone[h] = stratum({"seeds": sorted(g["seeds"]), "year": g["year"]}, role)
        else:
            stratum_alone[h] = "D"
    merged_of = {}
    for n, c in enumerate(sorted(clusters, key=lambda c: norm(G[min(c, key=key)]["title"])), 1):
        c = sorted(c, key=key)
        kept = c[0]
        seeds = set().union(*(G[h]["seeds"] for h in c))
        merged = stratum({"seeds": sorted(seeds), "year": G[kept]["year"]}, role) if seeds else "D"
        if merged != stratum_alone[kept]:
            changed[(stratum_alone[kept], merged)] += 1
        cl_types[" + ".join(sorted((G[h]["type"] if not G[h]["preprint"] else "preprint") for h in c))] += 1
        for rank, h in enumerate(c):
            merged_of[h] = merged
            if h != kept:
                rules = set().union(*(edges.get(frozenset((h, o)), set()) for o in c))
                rule = next(r_ for r_ in RULES if r_ in rules)
                by_rule[rule] += 1
                srcs = {"openalex" if G[o]["openalex"] else "semantic scholar" for o in (h, kept)}
                kind = ("within OpenAlex" if srcs == {"openalex"} else
                        "within Semantic Scholar" if srcs == {"semantic scholar"} else "Semantic Scholar and OpenAlex")
                kinds[kind] += 1
                pre += G[h]["preprint"] != G[kept]["preprint"]
            for i in sorted(G[h]["ids"], key=lambda i: (i != h, i)):
                r = R[i]
                rows.append({"id": i, "kept": kept, "rule": "kept" if i == kept else (
                                 alias_rule.get(i, "alias") if i != h else rule if h != kept else "kept"),
                             "duplicate": "no" if i != h else ("kept" if h == kept else "yes"),
                             "cluster": n, "rank": rank, "source": r["source"], "type": r["type"],
                             "preprint": "yes" if r["preprint"] else "no", "year": r["year"] or "",
                             "doi": r["doi"], "items": " ".join(r["items"]), "stratum": stratum_alone[h],
                             "stratum_merged": merged, "seeds_merged": " ".join(sorted(seeds)), "title": r["title"]})
    # alias groups of one work only: the Semantic Scholar record and its OpenAlex record
    in_cluster = {h for c in clusters for h in c}
    n_alias = 0
    for h, g in sorted(G.items()):
        if h in in_cluster or len(g["ids"]) == 1:
            continue
        for i in sorted(g["ids"], key=lambda i: (i != h, i)):
            r = R[i]
            n_alias += i != h
            rows.append({"id": i, "kept": h, "rule": "kept" if i == h else alias_rule.get(i, "alias"),
                         "duplicate": "kept" if i == h else "no", "cluster": "", "rank": 0, "source": r["source"],
                         "type": r["type"], "preprint": "yes" if r["preprint"] else "no", "year": r["year"] or "",
                         "doi": r["doi"], "items": " ".join(r["items"]), "stratum": stratum_alone[h],
                         "stratum_merged": stratum_alone[h], "seeds_merged": " ".join(sorted(g["seeds"])),
                         "title": r["title"]})
    fields = ["id", "kept", "rule", "duplicate", "cluster", "rank", "source", "type", "preprint", "year", "doi",
              "items", "stratum", "stratum_merged", "seeds_merged", "title"]
    with open(ROOT / "corpus/duplicate-of.csv", "w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=fields)
        wr.writeheader()
        wr.writerows(rows)

    # figures
    moved = collections.Counter(f"{r_['stratum']}>{r_['stratum_merged']}" for r_ in rows
                                if r_["duplicate"] == "yes" and r_["stratum"] != r_["stratum_merged"])
    linked = sum(len(c) - 1 for c in clusters)
    cand = [h for h in G if G[h]["openalex"] and R[h]["set"] == "candidates"]
    cand_linked = [h for c in clusters for h in sorted(c, key=key)[1:] if h in cand]
    # candidates (strata A-C) after the merge: kept records that are candidates, or that take
    # a candidate in (a kept record of stratum D or S2 only that absorbs a candidate counts)
    after = collections.Counter()
    gone = {h for c in clusters for h in sorted(c, key=key)[1:]}
    for h in cand:
        if h not in gone:
            after[merged_of.get(h, stratum_alone[h])] += 1
    for c in clusters:
        k = sorted(c, key=key)[0]
        if k not in cand and any(h in cand for h in c):
            after[merged_of[k]] += 1
    d_works = [h for h in G if G[h]["openalex"] and R[h]["set"] == "stratum D"]
    d_gone = [h for h in d_works if h in gone]
    d_promoted = [h for h in d_works if h not in gone and merged_of.get(h, "D") != "D"]
    s2only = [h for h in G if not G[h]["openalex"] and R[h]["set"] == "citing papers"]
    s2only_gone = [h for h in s2only if h in gone]
    # items: the full texts read, by canonical work
    canon = {}
    for c in clusters:
        k = sorted(c, key=key)[0]
        for h in c:
            for i in G[h]["ids"]:
                canon[i] = k
    for h, g in G.items():
        for i in g["ids"]:
            canon.setdefault(i, h)

    def item_work(x):
        return canon["s2:" + x[6:]] if x.startswith("s2orc:") else canon[x]
    by_work = collections.defaultdict(list)
    for it in items:
        by_work[item_work(it["item"])].append(it["item"])
    item_dup = {w: xs for w, xs in by_work.items() if len(xs) > 1}
    item_kind = collections.Counter()
    for w, xs in item_dup.items():
        heads = {head_of["s2:" + x[6:]] if x.startswith("s2orc:") else head_of[x] for x in xs}
        srcs = "+".join(sorted({x.split(":")[0] for x in xs}))
        item_kind[("same record" if len(heads) == 1 else "versions") + f", {srcs}"] += 1
    J = {"clusters": len(clusters), "records": sum(len(c) for c in clusters), "linked": linked,
         "linked_by_kind": dict(kinds.most_common()), "linked_by_rule": {r_: by_rule[r_] for r_ in RULES},
         "linked_preprint_published": pre,
         "aliases": n_alias, "s2_harvest": s2_stamp, "title_pairs_without_shared_author": no_shared_author,
         "candidates": len(cand), "candidates_linked": len(cand_linked), "after": sum(after.values()),
         "after_by_stratum": dict(sorted(after.items())),
         "stratum_changes": {f"{a}>{b}": n for (a, b), n in changed.items()},
         "stratum_changes_total": sum(changed.values()),
         "linked_stratum_changes": dict(moved.most_common()),
         "stratum_d": len(d_works), "stratum_d_linked": len(d_gone), "stratum_d_promoted": len(d_promoted),
         "s2_only": len(s2only), "s2_only_linked": len(s2only_gone),
         "items": len(items), "items_works": len(by_work), "items_extra": len(items) - len(by_work),
         "items_works_with_two": len(item_dup), "items_dup_by_kind": dict(item_kind.most_common()),
         "cluster_types": dict(cl_types.most_common()),
         "macro_prefix": "dup", "generated_by": "scripts/dedupe.py"}
    M = {"clusters": J["clusters"], "records": J["records"], "linked": linked, "aliases": n_alias,
         "within-openalex": kinds["within OpenAlex"], "s2-openalex": kinds["Semantic Scholar and OpenAlex"],
         "within-s2": kinds["within Semantic Scholar"], "preprint-published": pre,
         "rule-doi": by_rule["doi"], "rule-arxiv": by_rule["arxiv"], "rule-title": by_rule["title"],
         "rule-preprint": by_rule["preprint"], "candidates": len(cand), "candidates-linked": len(cand_linked),
         "after": J["after"], "stratum-changes": J["stratum_changes_total"],
         "d-linked": len(d_gone), "d-promoted": len(d_promoted), "s2only": len(s2only),
         "s2only-linked": len(s2only_gone), "linked-stratum-moved": sum(moved.values()), "items": len(items), "items-works": len(by_work),
         "items-extra": len(items) - len(by_work), "items-works-two": len(item_dup)}
    J["macros"] = {k: f"{v:,}" if isinstance(v, int) else v for k, v in M.items()}
    L = ["# Duplicates: one work, one kept record\n",
         "Computed by `scripts/dedupe.py` over the OpenAlex candidates, the works of stratum D, the "
         f"Semantic Scholar records (harvest `{s2_stamp}` and item metadata) and the full texts read "
         "(`screening/items.jsonl`); the map is `corpus/duplicate-of.csv` (record → kept record, rule), "
         "applied by every analysis through `strata.canonical`. Rules and the choice of the kept record: "
         "the header of the script.\n",
         f"- Aliases (a Semantic Scholar record that is an OpenAlex record, by DOI or arXiv DOI): {n_alias}; "
         "not duplicates.",
         f"- Clusters of distinct records of one work: **{len(clusters)}**, {J['records']} records; "
         f"records linked to a kept one: **{linked}**",
         "- Linked records by kind: " + ", ".join(f"{k} {v}" for k, v in kinds.most_common()) +
         f"; a preprint and its published version: {pre}",
         "- Linked records by rule: " + ", ".join(f"{r_} {by_rule[r_]}" for r_ in RULES) +
         f"; pairs of equal titles left apart because no author is shared: {no_shared_author}",
         f"- OpenAlex candidates (strata A to C): {len(cand)}; linked to another record: {len(cand_linked)}; "
         f"distinct works after the merge: {J['after']} (" + ", ".join(f"{k} {after[k]}" for k in sorted(after)) + ")",
         f"- Works of stratum D: {len(d_works)}; linked to another record: {len(d_gone)}; kept but citing a seed "
         f"once merged: {len(d_promoted)}",
         f"- Works only Semantic Scholar has: {len(s2only)}; linked to an OpenAlex or other record: {len(s2only_gone)}",
         f"- Clusters whose merged stratum differs from that of the kept record alone: {sum(changed.values())}" +
         (" (" + ", ".join(f"{a} to {b}: {n}" for (a, b), n in changed.items()) + ")" if changed else "") +
         f"; linked records whose own stratum differs from that of their work: {sum(moved.values())}" +
         (" (" + ", ".join(f"{k.replace('>', ' to ')}: {n}" for k, n in moved.most_common()) + ")" if moved else ""),
         f"- Full texts read (items): {len(items)}, of {len(by_work)} distinct works; works read through two "
         f"items or more: {len(item_dup)} ({len(items) - len(by_work)} items beyond the first); " +
         ", ".join(f"{k} {v}" for k, v in item_kind.most_common()) + "\n",
         "## Clusters by the types of their records\n",
         table(list(cl_types.most_common()), ["types", "clusters"]) + "\n",
         "## Clusters\n",
         table([(r_["cluster"], r_["id"], "kept" if r_["duplicate"] == "kept" else r_["rule"], r_["type"],
                 r_["year"], r_["doi"] or "-", r_["items"] or "-", f"{r_['stratum']}→{r_['stratum_merged']}",
                 r_["title"][:70].replace("|", "/"))
                for r_ in rows if r_["cluster"] != "" and r_["duplicate"] != "no"],
               ["cluster", "record", "rule", "type", "year", "DOI", "items", "stratum", "title"]) + "\n"]
    (ROOT / "results/duplicates.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (ROOT / "results/duplicates.json").write_text(json.dumps(J, indent=1) + "\n", encoding="utf-8")
    print(f"results/duplicates.md: {len(clusters)} clusters, {linked} records linked, {n_alias} aliases; "
          f"items {len(items)} -> {len(by_work)} works")
    return 0


if __name__ == "__main__":
    sys.exit(main())
