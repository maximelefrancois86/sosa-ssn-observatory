#!/usr/bin/env python3
"""What the Semantic Scholar harvest adds to the OpenAlex candidate corpus.

    python3 -I scripts/compare_sources.py     # writes results/sources.md

Reads the last Semantic Scholar harvest in raw/ (scripts/harvest_s2.py) and the OpenAlex
candidate corpus. A Semantic Scholar paper is the same work as an OpenAlex candidate when
scripts/dedupe.py puts them in one work (corpus/duplicate-of.csv: equal DOI or arXiv DOI, an
alias; equal titles of near years, a preprint and its version: a duplicate); a paper without
a corpus id, which dedupe.py does not see, by equal DOI or equal normalised title within a
year. The papers that are no candidate are counted as distinct works, one per kept record.
"""
import collections
import gzip
import json
import pathlib
import re
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from strata import ROOT, canonical, load_corpus, load_seeds, merged_stratum  # noqa: E402


def norm(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def table(rows, head):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def pct(n, d):
    return f"{100 * n / d:.1f} %" if d else "—"


def main():
    manifest_path = sorted(ROOT.glob("raw/*-s2-manifest.json"))[-1]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    stamp = manifest["stamp"]
    seeds = load_seeds()
    role = {s["key"]: s["role"] for s in seeds}

    corpus = load_corpus()
    by_doi = {w["doi"].lower(): w for w in corpus if w["doi"]}
    by_title = collections.defaultdict(list)
    for w in corpus:
        by_title[norm(w["title"])].append(w)

    cand_works = {canonical(f"openalex:{w['openalex']}") for w in corpus}

    def work(paper):
        cid = (paper.get("externalIds") or {}).get("CorpusId")
        return canonical(f"s2:{int(cid)}") if cid else f"s2paper:{paper['paperId']}"

    def match(paper):
        if (paper.get("externalIds") or {}).get("CorpusId"):
            return work(paper) in cand_works
        doi = ((paper.get("externalIds") or {}).get("DOI") or "").lower()
        if doi and doi in by_doi:
            return by_doi[doi]
        for w in by_title.get(norm(paper.get("title")), []):
            if paper.get("year") and w["year"] and abs(paper["year"] - w["year"]) <= 1:
                return w
        return None

    papers, seeds_of, contexts = {}, collections.defaultdict(set), collections.Counter()
    per_seed = []
    for entry in manifest["seeds"]:
        key = entry["key"]
        path = ROOT / f"raw/{stamp}-s2-cites-{key}.jsonl.gz"
        if not path.exists():
            per_seed.append((key, "not found", "—", "—"))
            continue
        matched = unmatched = 0
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                p = rec.get("citingPaper") or {}
                if not p.get("paperId"):
                    continue
                papers[p["paperId"]] = p
                seeds_of[p["paperId"]].add(key)
                contexts["records"] += 1
                contexts["with contexts"] += bool(rec.get("contexts"))
                if match(p):
                    matched += 1
                else:
                    unmatched += 1
        per_seed.append((key, matched + unmatched, matched, unmatched))

    new_papers = {pid: p for pid, p in papers.items() if not match(p)}
    # one per work: the papers of one work (scripts/dedupe.py) count once, with the seeds of all
    new = {}
    for pid, p in new_papers.items():
        new.setdefault(work(p), []).append(pid)

    def stratum(k):
        pids = new[k]
        roles = {role[s] for pid in pids for s in seeds_of[pid]}
        year = next((papers[pid].get("year") for pid in pids if papers[pid].get("year")), None)
        alone = "A" if roles - {"lineage"} else ("B" if (year or 0) >= 2018 else "C")
        return merged_stratum(k, alone) if k.startswith("s2:") else alone

    st = collections.Counter(stratum(k) for k in new)
    # the works only Semantic Scholar has whose full text S2ORC holds: items, read and coded
    held = {canonical(json.loads(line)["item"]) for line in open(ROOT / "screening/items.jsonl", encoding="utf-8")}
    with_text = [k for k in new if k in held]
    st_text = collections.Counter(stratum(k) for k in with_text)
    found = len(papers) - len(new_papers)
    L = ["# Semantic Scholar against the OpenAlex candidate corpus\n",
         f"Semantic Scholar harvest `{stamp}`, OpenAlex corpus of `results/scoping.md`; computed by "
         "`scripts/compare_sources.py`. Same work: equal DOI, or equal normalised title within "
         "one year.\n",
         f"- Distinct citing papers in Semantic Scholar: {len(papers)}; already OpenAlex "
         f"candidates: {found} ({pct(found, len(papers))}); not in the OpenAlex corpus: {len(new_papers)} "
         f"papers, **{len(new)} distinct works** (scripts/dedupe.py)",
         f"- Of these, by the strata rule (review/101): A {st['A']}, B {st['B']}, C {st['C']}; with a full text "
         f"in S2ORC (items, read and coded like the candidates): {len(with_text)} (A {st_text['A']}, B {st_text['B']}, "
         f"C {st_text['C']}); the others are not in the analyses yet",
         f"- Citation records with citation contexts: {contexts['with contexts']} of "
         f"{contexts['records']} ({pct(contexts['with contexts'], contexts['records'])})\n",
         "## Per seed\n",
         table(per_seed, ["seed", "citing papers in Semantic Scholar", "in the OpenAlex corpus",
                          "not in it"]) + "\n"]
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / "sources.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    F = {"harvest": stamp, "s2_citing": len(papers), "in_openalex": found, "not_in_openalex": len(new),
         "not_in_openalex_papers": len(new_papers), "not_in_openalex_with_text": len(with_text),
         "not_in_openalex_with_text_by_stratum": {k: st_text[k] for k in "ABC"}, "candidate_works": len(cand_works),
         "candidate_works_not_in_s2": len(cand_works - {work(p) for p in papers.values()}),
         "not_in_openalex_by_stratum": {k: st[k] for k in "ABC"},
         "citation_records": contexts["records"], "with_contexts": contexts["with contexts"],
         "per_seed": {k: {"s2": a, "in_openalex": m, "not_in_openalex": u} for k, a, m, u in per_seed}}
    (out / "sources.json").write_text(json.dumps(F, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"results/sources.md: {len(papers)} Semantic Scholar papers, {len(new)} not in OpenAlex")
    return 0


if __name__ == "__main__":
    sys.exit(main())
