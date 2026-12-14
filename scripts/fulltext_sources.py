#!/usr/bin/env python3
"""Where the full texts come from, which are missing, and a check of the cut of the bibliography.

    python3 -I scripts/fulltext_sources.py                 # results/fulltext-sources.{md,json}
    python3 -I scripts/fulltext_sources.py --show-sample DIR
        # writes DIR/bib-cut-sample.md: for each work of the sample, the text around the cut,
        # for a person or an agent to judge (DIR outside the repository: it holds text of papers)

Reads screening/items.jsonl (scripts/build_items.py: one item per full text, from S2ORC or from
a retrieval run), the retrieval manifests raw/*-oa-fulltext-manifest.json (which run gave each
PDF text: the PDF locations of OpenAlex, the landing pages, the retry by Semantic Scholar and
Europe PMC, or the PDFs fetched by hand from the page of scripts/download_desk.py), the
OpenAlex candidate corpus and the stratum D of the full-text search.

1. **Sources**: the full texts by source and by stratum. A PDF fetched by hand is counted as
   obtained through the subscriptions of the institution when OpenAlex has the work as closed
   access and its DOI is on IEEE Xplore, ScienceDirect or the ACM Digital Library (the
   platforms that the school subscribes to, scripts/download_desk.py), and as an open copy
   fetched by hand otherwise (an open-access work that the scripts could not download, a
   publisher or repository behind a bot challenge, a French thesis).
2. **Missing**: the candidates of strata A and B, and the works of stratum D with a strong
   signal, that have no full text, by stratum, by open-access status, and by platform (DOI
   prefix, the table of scripts/closed_access.py). Stratum C is not sought (RQ1 only).
3. **Cut of the bibliography**: in a text extracted from a PDF, scripts/build_items.py cuts
   the body before the last heading that opens a reference list. A seeded random sample of
   these texts is drawn; the verdicts on it (right, too early, too late) are read from
   protocol/bib-cut-checked.toml, written by an agent who read the text around each cut: an
   agent check, not a decision of the readers. Some heuristics are computed for each work of
   the sample beside the verdicts.

The texts are counted as texts in section 1 (a second text of one work, its preprint for
instance, counts, and their number is given apart); the works of sections 2 and 3 are counted
once per work, with the stratum of the merged work (scripts/dedupe.py,
corpus/duplicate-of.csv), and a work has a text when any of its records has one. Standard
library only.
"""
import argparse
import collections
import gzip
import json
import pathlib
import random
import re
import sys
import tomllib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from article_macros import num, pct  # noqa: E402
from build_items import REFS  # noqa: E402
from closed_access import PLATFORM  # noqa: E402
from strata import ROOT, canonical, load_corpus, load_seeds, merged_stratum, stratum, wrong_texts  # noqa: E402

SUBSCRIBED = {"IEEE Xplore", "IBM (IEEE Xplore)", "ScienceDirect (Elsevier)", "ACM Digital Library"}
SAMPLE_SEED, SAMPLE_SIZE = 20261114, 30
SOURCES = [("s2orc", "S2ORC"), ("locations", "PDF locations of OpenAlex"),
           ("landing", "Landing pages (citation_pdf_url)"), ("retry", "Retry: Semantic Scholar, Europe PMC"),
           ("subscription", "By hand, through the subscriptions"), ("by-hand-open", "By hand, open copies")]
# a line of a reference list: [12] …, 12. Name, …; or a line with a year and "et al." or a DOI
REFLINE = re.compile(r"^\s*(\[\d{1,3}\]|\d{1,3}\.\s+[A-Z])|\bet al\b.*\b(19|20)\d\d\b|\bdoi\b|10\.\d{4,9}/", re.I)


def table(rows, head):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def platform(doi):
    p = (doi or "").split("/")[0]
    return PLATFORM.get(p, p) if p else "no DOI"


def is_closed(oa_status):
    return oa_status in ("closed", "", None)


def giving_runs():
    """openalex id -> (manifest, entry) of the run whose text scripts/build_items.py takes:
    the latest complete run with a text, wrong texts aside."""
    wrong, taken = wrong_texts(), {}
    for mpath in sorted(ROOT.glob("raw/*-oa-fulltext-manifest.json"), reverse=True):
        man = json.loads(mpath.read_text(encoding="utf-8"))
        if not man.get("complete"):
            continue
        for e in man["works"]:
            txt = ROOT / f"fulltext/oa-pdf/{man['stamp']}/{e['openalex']}.txt"
            if e["outcome"] != "text" or not txt.exists() or e["openalex"] in taken \
                    or (man["stamp"], e["openalex"]) in wrong:
                continue
            taken[e["openalex"]] = (man, e)
    return taken


def source_of(man, e):
    p = man.get("pass")
    if p == "landing pages":
        return "landing"
    if p == "retry":
        return "retry"
    if p == "manual":
        return "subscription" if is_closed(e.get("oa_status")) and platform(e.get("doi")) in SUBSCRIBED \
            else "by-hand-open"
    return "locations"


def text_of(man, e):
    txt = ROOT / f"fulltext/oa-pdf/{man['stamp']}/{e['openalex']}.txt"
    # the same text as scripts/build_items.py reads: hyphenation at line ends undone
    return re.sub(r"-\n(?=[a-z])", "", txt.read_text(encoding="utf-8", errors="replace"))


def cut_facts(text):
    heads = list(REFS.finditer(text))
    cut = heads[-1].start() if heads else len(text)
    body, rest = text[:cut], text[cut:]

    def refshare(chunk):
        lines = [ln for ln in chunk.splitlines() if ln.strip()]
        return round(sum(bool(REFLINE.search(ln)) for ln in lines) / len(lines), 2) if lines else 0.0
    return {"headings": len(heads), "cut_at": round(cut / max(1, len(text)), 3),
            "chars": len(text), "body_tail_refshare": refshare(body[-3000:]),
            "after_refshare": refshare(rest[:6000]) if heads else None,
            "after_words": len(rest.split())}


def sample(oa_items):
    # drawn among the PDF texts held when the sample was checked (2026-11-14): the texts of the
    # works taken in from an observatory watch (harvest_openalex.py --take-in) are left out, so
    # that the sample and its verdicts stay the same
    from strata import load_corpus
    later = {w["openalex"] for w in load_corpus() if w.get("intake")}
    ids = sorted(i for i in oa_items if i not in later)
    return sorted(random.Random(SAMPLE_SEED).sample(ids, min(SAMPLE_SIZE, len(ids))))


def show_sample(outdir, oa_items, runs):
    outdir = pathlib.Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    L = [f"# Sample of the cut of the bibliography (seed {SAMPLE_SEED}): text of papers, not to be copied\n"]
    for w in sample(oa_items):
        man, e = runs[w]
        text = text_of(man, e)
        f = cut_facts(text)
        heads = list(REFS.finditer(text))
        L.append(f"\n\n======== {w} ({man['stamp']}, stratum {e.get('stratum')}) {json.dumps(f)}")
        L.append("headings at: " + ", ".join(f"{h.start() / max(1, len(text)):.3f} {h.group(0).strip()!r}" for h in heads))
        other = [m for m in re.finditer(r"(?im)^.{0,30}\b(references|bibliography)\b.{0,40}$", text)]
        L.append("other lines naming a reference list: " + "; ".join(
            f"{m.start() / max(1, len(text)):.3f} {m.group(0).strip()[:60]!r}" for m in other[:12]))
        cut = heads[-1].start() if heads else len(text)
        L.append("---- before the cut ----\n" + text[max(0, cut - 1500):cut])
        L.append("---- after the cut ----\n" + text[cut:cut + 1500])
        if heads and len(text) - cut > 3000:
            L.append("---- end of the text ----\n" + text[-1500:])
    (outdir / "bib-cut-sample.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(outdir / "bib-cut-sample.md")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--show-sample", metavar="DIR")
    args = ap.parse_args(argv)

    role = {s["key"]: s["role"] for s in load_seeds()}
    corpus = load_corpus()
    items = [json.loads(line) for line in open(ROOT / "screening/items.jsonl", encoding="utf-8")]
    runs = giving_runs()
    oa_items = {it["item"].split(":", 1)[1]: it for it in items if it["source"] == "oa-pdf"}
    missing_run = [w for w in oa_items if w not in runs]
    if missing_run:
        raise SystemExit(f"texts of items.jsonl that no run gives: {missing_run[:5]}")
    if args.show_sample:
        show_sample(args.show_sample, oa_items, runs)
        return 0

    # every full text held counts in section 1, a second text of one work too (stated apart);
    # the stratum is that of the merged work, and sections 2 and 3 count works (scripts/dedupe.py)
    for it in items:
        it["stratum"] = merged_stratum(it["item"], it["stratum"])
    with_text = {canonical(it["item"]) for it in items}

    # 1. sources by stratum (every full text held)
    src = collections.Counter()
    for it in items:
        if it["source"] == "s2orc":
            src[("s2orc", it["stratum"])] += 1
        else:
            man, e = runs[it["item"].split(":", 1)[1]]
            src[(source_of(man, e), it["stratum"])] += 1
    strata = ["A", "B", "C", "D"]

    # 2. what is missing: OpenAlex candidates of A and B; stratum D (OpenAlex search) by signal
    s2orc_dois = {it["doi"] for it in items if it["source"] == "s2orc" and it["doi"]}
    own = lambda w: (w["doi"] and w["doi"].lower() in s2orc_dois) or w["openalex"] in oa_items  # noqa: E731
    have = lambda w: canonical(f"openalex:{w['openalex']}") in with_text or own(w)  # noqa: E731
    have_via_version = 0
    pop = collections.Counter()
    miss = collections.Counter()
    miss_platform = collections.defaultdict(collections.Counter)
    miss_rows = []
    for w in corpus:
        k = canonical(f"openalex:{w['openalex']}")
        if k.startswith("openalex:") and k != f"openalex:{w['openalex']}":
            continue  # a duplicate of another OpenAlex record: counted under its kept record
        st = merged_stratum(k, stratum(w, role))
        if st not in ("A", "B"):
            continue
        pop[st] += 1
        if have(w):
            have_via_version += not own(w)
            continue
        access = "no DOI" if not w["doi"] else ("closed" if is_closed(w["oa_status"]) else "open")
        miss[(st, access)] += 1
        if w["doi"]:
            miss_platform[platform(w["doi"])][st] += 1
        miss_rows.append((w["openalex"], st, access))
    with gzip.open(ROOT / "corpus/stratum-d-candidates.jsonl.gz", "rt", encoding="utf-8") as f:
        d_rows = [json.loads(line) for line in f]
    d_pop, d_have = collections.Counter(), collections.Counter()
    for w in d_rows:
        if canonical(f"openalex:{w['openalex']}") != f"openalex:{w['openalex']}":
            continue  # a duplicate of another record, counted there
        d_pop[w["signal"]] += 1
        d_have[w["signal"]] += bool(have(w))
    d_s2orc_only = len({canonical(it["item"]) for it in items if it["source"] == "s2orc" and it["stratum"] == "D"
                        and not canonical(it["item"]).startswith("openalex:")})

    # 3. the cut of the bibliography, on the seeded sample
    check_path = ROOT / "protocol/bib-cut-checked.toml"
    checked = {}
    if check_path.exists():
        checked = {c["openalex"]: c for c in tomllib.loads(check_path.read_text(encoding="utf-8")).get("work", [])}
    smp = sample(oa_items)
    facts = {w: cut_facts(text_of(*runs[w])) for w in smp}
    verdicts = collections.Counter(checked[w]["verdict"] for w in smp if w in checked)
    unchecked = [w for w in smp if w not in checked]
    if unchecked and checked:
        raise SystemExit(f"works of the sample without a verdict in {check_path.name}: {unchecked}")
    pool_cut = sum(1 for w in oa_items if oa_items[w].get("refs_cut"))

    L = ["# Full texts: sources, missing works, and the cut of the bibliography\n",
         "Computed by `scripts/fulltext_sources.py` from `screening/items.jsonl` (scripts/build_items.py), "
         "the retrieval manifests `raw/*-oa-fulltext-manifest.json`, the candidate corpus and stratum D. "
         "A PDF fetched by hand counts as obtained through the subscriptions when the work is closed "
         "access in OpenAlex and on IEEE Xplore, ScienceDirect or the ACM Digital Library.\n",
         "## Full texts by source and stratum\n",
         table([(label, *[src[(k, s)] for s in strata], sum(src[(k, s)] for s in strata)) for k, label in SOURCES]
               + [("All", *[sum(src[(k, s)] for k, _ in SOURCES) for s in strata], len(items))],
               ["source", *strata, "all"]) + "\n",
         "## Strata A and B: candidates without a full text\n",
         table([(s, pop[s], pop[s] - sum(miss[(s, a)] for a in ("closed", "open", "no DOI")),
                 miss[(s, "closed")], miss[(s, "open")], miss[(s, "no DOI")],
                 sum(miss[(s, a)] for a in ("closed", "open", "no DOI"))) for s in ("A", "B")],
               ["stratum", "candidates", "with a full text", "missing, closed", "missing, open access",
                "missing, no DOI", "missing"]) + "\n",
         f"Works with a text through another of their records only (corpus/duplicate-of.csv, an arXiv "
         f"preprint of the article for instance): {have_via_version}. Full texts held: {len(items)}, of "
         f"{len(with_text)} distinct works; {len(items) - len(with_text)} are a second text of a work.\n",
         "### Missing works with a DOI, by platform\n",
         table([(p, c["A"], c["B"], c["A"] + c["B"]) for p, c in
                sorted(miss_platform.items(), key=lambda kv: (-(kv[1]["A"] + kv[1]["B"]), kv[0]))],
               ["platform", "A", "B", "all"]) + "\n",
         "## Stratum D (OpenAlex full-text search), by signal\n",
         table([(s, d_pop[s], d_have[s], d_pop[s] - d_have[s]) for s in ("strong", "weak", "early")],
               ["signal", "works", "with a full text", "without"]) + "\n",
         f"Works of stratum D found by the S2ORC scan only (their full text is in S2ORC): {d_s2orc_only}.\n",
         "## Cut of the bibliography in the PDF texts: seeded sample, agent check\n",
         f"Texts with a reference heading found and cut: {pool_cut} of {len(oa_items)}. Sample of "
         f"{len(smp)} (seed {SAMPLE_SEED}); verdicts from `protocol/bib-cut-checked.toml` "
         "(agent check, not a decision of the readers).\n",
         table([(w, facts[w]["headings"], facts[w]["cut_at"], facts[w]["body_tail_refshare"],
                 facts[w]["after_refshare"], checked.get(w, {}).get("verdict", "—")) for w in smp],
               ["work", "reference headings", "cut at (share of text)", "reference-like lines, end of body",
                "reference-like lines, after the cut", "verdict"]) + "\n",
         "Verdicts: " + ", ".join(f"{k} {v}" for k, v in verdicts.most_common()) + "\n"]
    (ROOT / "results/fulltext-sources.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    macros = {}
    for k, _ in SOURCES:
        for s in strata:
            macros[f"{k}-{s.lower()}"] = num(src[(k, s)])
        macros[k] = num(sum(src[(k, s)] for s in strata))
    for s in strata:
        macros[f"all-{s.lower()}"] = num(sum(src[(k, s)] for k, _ in SOURCES))
    macros["all"] = num(len(items))
    macros["by-hand"] = num(sum(src[(k, s)] for k in ("subscription", "by-hand-open") for s in strata))
    macros["scripted-pdf"] = num(sum(src[(k, s)] for k in ("locations", "landing", "retry") for s in strata))
    for s in ("A", "B"):
        m_ = sum(miss[(s, a)] for a in ("closed", "open", "no DOI"))
        macros[f"pop-{s.lower()}"] = num(pop[s])
        macros[f"have-{s.lower()}"] = num(pop[s] - m_)
        macros[f"have-{s.lower()}-pct"] = pct(pop[s] - m_, pop[s])
        macros[f"miss-{s.lower()}"] = num(m_)
        macros[f"miss-{s.lower()}-pct"] = pct(m_, pop[s])
        for a, key in (("closed", "closed"), ("open", "open"), ("no DOI", "no-doi")):
            macros[f"miss-{s.lower()}-{key}"] = num(miss[(s, a)])
    for s in ("A", "B", "C"):  # S2ORC texts of works that only Semantic Scholar lists as citing a seed
        macros[f"s2only-{s.lower()}"] = num(sum(1 for it in items if it["source"] == "s2orc" and it["stratum"] == s
                                                and it["stratum_from"] == "semantic scholar"))
    macros["miss-ab"] = num(len(miss_rows))
    macros["have-via-version"] = num(have_via_version)
    macros["works"] = num(len(with_text))
    macros["second-texts"] = num(len(items) - len(with_text))
    top = sorted(miss_platform.items(), key=lambda kv: (-(kv[1]["A"] + kv[1]["B"]), kv[0]))
    for i, (p, c) in enumerate(top[:4], 1):
        macros[f"miss-platform-{i}-name"] = p.replace("&", "\\&")
        macros[f"miss-platform-{i}"] = num(c["A"] + c["B"])
    for sg in ("strong", "weak", "early"):
        macros[f"d-{sg}"] = num(d_pop[sg])
        macros[f"d-{sg}-have"] = num(d_have[sg])
        macros[f"d-{sg}-miss"] = num(d_pop[sg] - d_have[sg])
    macros["d-s2orc-only"] = num(d_s2orc_only)
    # the weak signals sought: a seeded sample (scripts/harvest_oa_fulltext.py --population d)
    d_runs = [json.loads(m.read_text(encoding="utf-8")) for m in sorted(ROOT.glob("raw/*-oa-fulltext-manifest.json"))]
    d_runs = [m for m in d_runs if m.get("population") == "d" and m.get("complete")]
    if d_runs:
        macros["d-weak-sought"] = num(d_runs[-1].get("weak_sample") or 0)
    macros["pdf-texts"] = num(len(oa_items))
    macros["pdf-refs-cut"] = num(pool_cut)
    macros["cut-sample"] = num(len(smp))
    macros["cut-checked"] = num(sum(verdicts.values()))
    for v in ("right", "too early", "too late"):
        macros[f"cut-{v.replace(' ', '-')}"] = num(verdicts[v])
        macros[f"cut-{v.replace(' ', '-')}-pct"] = pct(verdicts[v], sum(verdicts.values()))
    F = {"generated_by": "scripts/fulltext_sources.py", "macro_prefix": "ftget",
         "sources": {k: {s: src[(k, s)] for s in strata} for k, _ in SOURCES},
         "missing_ab": {s: {a: miss[(s, a)] for a in ("closed", "open", "no DOI")} for s in ("A", "B")},
         "missing_by_platform": {p: dict(c) for p, c in top},
         "stratum_d": {sg: {"works": d_pop[sg], "with_text": d_have[sg]} for sg in ("strong", "weak", "early")},
         "cut_sample": {"seed": SAMPLE_SEED, "works": smp, "facts": facts, "verdicts": dict(verdicts)},
         "macros": macros}
    (ROOT / "results/fulltext-sources.json").write_text(json.dumps(F, indent=1, ensure_ascii=False) + "\n",
                                                        encoding="utf-8")
    print(f"results/fulltext-sources.md: {len(items)} full texts; {len(miss_rows)} candidates of A and B "
          f"missing; cut verdicts {dict(verdicts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
