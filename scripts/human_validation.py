#!/usr/bin/env python3
"""Targeted human validation of the figures of the papers (record review/106).

Two workbooks for a human reader (Maxime, 2026-11-15), and the figures read back from them:

    ~/.venvs/sosa-article/bin/python -I scripts/human_validation.py sheets
    ~/.venvs/sosa-article/bin/python -I scripts/human_validation.py read
    ~/.venvs/sosa-article/bin/python -I scripts/validation_server.py --port 18765

`sheets` writes, in validation/ (ignored by git: the workbooks quote the full texts):

- `names.xlsx`: every prefixed name that scripts/usage_patterns.py classes as an error (and the
  plurals, not counted as errors), one row per class and written name: the name the script
  expected, the number of works and occurrences, two passages of the text around it. The
  reader says whether it is an error (or an artefact of the PDF extraction, or not an error
  for another reason), and may correct the expected name. A second sheet has one row per
  work, for the names whose verdict depends on the work.
- `facts.xlsx`: the main facts of the papers that rest on model codes, each checked on a
  sample of the works it counts (drawn by a seeded hash): for each work, the code, the
  model's justification and quotations, links to the work and to its page in the explorer.
  The reader says whether the code is right.

A new version keeps what the reader filled in (matched by class and name, by work, by fact
and work), after a backup of the old file (`*.bak-<time>.xlsx`); while the file is open in
LibreOffice (its lock file exists), `sheets` writes `*.new.xlsx` beside it instead.

`read` takes the verdicts back into screening/human-validation/{names,facts}.csv (versioned:
no passage of the texts, only the names, the items and the verdicts), then computes
results/human-validation.json (macro prefix `hval`): per class of names, the names and works
confirmed; the works with at least one confirmed name error; per fact, the works checked, found
right, and the share with its Wilson 95% interval. Figures are given for what has been
checked: a verdict left empty counts as not checked.

The local validation desk imports workbook answers once and saves edits to
validation/decisions.json. When that file exists, `read` uses it by default;
`read --from-workbooks` explicitly selects workbook answers instead.

Downloaded data: run with -I. Needs openpyxl (venv ~/.venvs/sosa-article).
"""
import argparse
import collections
import csv
import datetime
import gzip
import hashlib
import json
import math
import pathlib
import re
import sys
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from strata import ROOT  # noqa: E402

RESULTS = ROOT / "results"
OUT = ROOT / "validation"
KEPT = ROOT / "screening/human-validation"
SITE = "https://ci.mines-stetienne.fr/sosa-ssn-observatory/"

NAME_VERDICTS = ["error", "not an error: PDF extraction artefact", "not an error: other", "unsure"]
FACT_VERDICTS = ["right", "wrong", "partly right", "unsure"]
PATTERN_VERDICTS = ["first coder", "second coder", "both", "other (comment)", "not-shown"]
# The blind coding of the modelling choices (round 6 of the ESWC review; Maxime, 2026-11-18,
# reduced on 2026-12-12 to the two questions on which the adjudication of the 24 disagreements
# finds most errors, behind pull requests #579 and #582): 50 works coded twice by the agents,
# drawn by a seeded hash among those where the first agent shows at least one of them; the
# reader codes them from the same excerpts, seeing no code. None had been coded under the
# four-question draw of 2026-11-18. Field of the web app -> (question of the codebook, its
# values, several values allowed).
PBLIND_N = 50
PBLIND_SEED = "patterns-blind-2026-12-12"
PBLIND = {
    "Property individuals": ("property_individuals", ["generic", "specific", "both", "class", "not-shown"], False),
    "System individuals": ("system_individuals", ["individual-devices", "generic-individuals", "types-and-instances",
                                                  "not-shown"], False),
}

# The facts of the papers that rest on model codes, and the sample checked for each. `figure`:
# a key figure of the explorer (its filter selects the works), or `pattern`: (question, value).
FACTS = [
    ("eng-use", "The work uses SOSA/SSN (E3 describes data with its terms, E4 reuses it in an ontology, E5 contributes to it)",
     {"figures": ["hyp-eng-ab-E3", "hyp-eng-ab-E4", "hyp-eng-ab-E5"]}, "engagement", 16),
    ("eng-no-use", "The work does not use SOSA/SSN (E0 not about it, E1 mentions it, E2 describes or compares it)",
     {"figures": ["hyp-eng-ab-E0", "hyp-eng-ab-E1", "hyp-eng-ab-E2"]}, "engagement", 16),
    ("ver-2017", "The work uses the 2017 version of SOSA/SSN", {"figures": ["hyp-ver-sosa-ssn-2017"]}, "version_used", 8),
    ("ver-xg", "The work uses the 2011 SSN-XG ontology", {"figures": ["hyp-ver-ssn-xg"]}, "version_used", 8),
    ("errors", "The work shows the errors coded", {"figures": ["hyp-err-works"]}, "errors", 8),
    ("pat-property-generic", "Property individuals: generic (one individual per kind of property)", {"pattern": ("property_individuals", "generic")}, None, 6),
    ("pat-property-specific", "Property individuals: feature-specific", {"pattern": ("property_individuals", "specific")}, None, 4),
    ("pat-source-catalogue", "Property source: taken from a catalogue", {"pattern": ("property_source", "catalogue")}, None, 5),
    ("pat-punning-yes", "Punning: the same IRI is a class and an individual", {"pattern": ("punning", "yes")}, None, 8),
    ("pat-system-devices", "Systems: devices as plain individuals", {"pattern": ("system_individuals", "individual-devices")}, None, 6),
    ("pat-system-types", "Systems: device types as classes, devices as their instances", {"pattern": ("system_individuals", "types-and-instances")}, None, 4),
    ("pat-result-literal", "Result: a simple literal", {"pattern": ("result_form", "simple-literal")}, None, 6),
    ("pat-unit-result-node", "Unit: on a result node", {"pattern": ("unit_placement", "on-result-node")}, None, 5),
    ("pat-time-resulttime", "Time: result time as a literal", {"pattern": ("time", "resultTime-literal")}, None, 5),
    ("pat-hosting-platform", "Hosting: a platform hosts the systems", {"pattern": ("hosting", "platform")}, None, 5),
    ("pat-location-geosparql", "Location: GeoSPARQL", {"pattern": ("location", "geosparql")}, None, 5),
    ("pat-location-own", "Location: a property of the work's own", {"pattern": ("location", "own-property")}, None, 5),
    ("pat-grouping-one", "Grouping: observations described one by one", {"pattern": ("grouping", "one-by-one")}, None, 5),
    ("pat-grouping-collection", "Grouping: sosa:ObservationCollection", {"pattern": ("grouping", "collection-sosa")}, None, 5),
    ("pat-feature-subclass", "Feature typing: domain classes declared subclasses of sosa:FeatureOfInterest", {"pattern": ("feature_typing", "subclass")}, None, 6),
]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def seeded(key, items):
    return sorted(items, key=lambda i: hashlib.sha256(f"{key}:{i}".encode()).hexdigest())


def work_links(w):
    doi = w.get("doi")
    link = f"https://doi.org/{doi}" if doi else (f"https://openalex.org/{w['id'][9:]}" if w["id"].startswith("openalex:") else "")
    return link, SITE + "#/work/" + urllib.parse.quote(w["id"], safe="")


# ---------------------------------------------------------------- names

def expected_name(prefix, local, cls, known):
    """The name the script would have expected, from the terms each version declares."""
    by_local = {}
    for p, names in known.items():
        for l in names:
            by_local.setdefault(l, []).append(p)
            by_local.setdefault(l.lower(), []).append(p)

    def best(l):
        ps = sorted(set(by_local.get(l, [])), key=lambda q: (q != prefix, q))  # the written prefix first
        return f"{ps[0]}:{l}" if ps else ""

    def rank(l):  # a term of the written prefix first
        return 0 if prefix in by_local.get(l, []) else 1

    lowmap = {l.lower(): l for ns in known.values() for l in ns}
    if cls == "case":
        l = lowmap.get(local.lower())
        return best(l) if l else ""
    if cls == "plural":
        l = lowmap.get(local[:-1].lower())
        return best(l) if l else ""
    if cls in ("misspelt", "undeclared"):
        import usage_patterns as up
        cands = sorted(((up.distance(local.lower(), k.lower(), cap=4), rank(k), abs(len(k) - len(local)), k) for k in lowmap.values()))
        trunc = sorted((k for k in lowmap.values() if len(local) >= 3 and k.lower().startswith(local.lower()) and k.lower() != local.lower()), key=lambda k: (rank(k), len(k)))
        if trunc:  # a name cut by the extraction (sosa:observed Property)
            return "cut? " + ", ".join(best(k) for k in trunc[:3])
        if cands and cands[0][0] <= (2 if cls == "misspelt" else 3):
            return ("" if cls == "misspelt" else "maybe ") + best(cands[0][-1])
        return ""
    if cls == "ns-sosa-term-as-ssn":
        return f"sosa:{local}"
    if cls.startswith("ns-ssn-term-as-sosa"):
        return f"ssn:{local} (2017; sosa:{local} from the 2023 edition)"
    if cls == "ns-xg-term-as-sosa":
        return f"ssn:{local} (SSN-XG namespace)"
    if cls == "ns-system-term-as-ssn":
        return f"ssn-system:{local}"
    if cls == "ns-ssn-ext-prefix":
        return f"sosa:{local}"
    if cls == "namespace written with # for /":
        return f"{prefix}:{local}, namespace ending with /"
    if cls.startswith("new-2023 (before"):
        return f"sosa:{local}, which did not exist yet"
    return ""


def passages(body, prefix, local, n=2, width=110):
    out = []
    pat = re.compile(r"(?<![\w/#.-])" + re.escape(prefix) + r"\s?:\s?" + re.escape(local) + r"(?![\w-])")
    if "written with #" in local:
        return out
    for m in pat.finditer(body):
        s, e = max(0, m.start() - width), min(len(body), m.end() + width)
        out.append("…" + " ".join(body[s:e].split()) + "…")
        if len(out) >= n:
            break
    return out


def names_rows():
    import usage_patterns as up
    data = json.loads((RESULTS / "usage-patterns.json").read_text(encoding="utf-8"))
    names = data["names"]
    errs = set(names["error_classes"])
    shown = errs | {"plural"}
    by_version, _ = up.term_sets()
    rev = {v: k for k, v in up.NS.items() if k != "xg"}
    known = {}
    for version, pairs in by_version.items():
        for ns, l in pairs:
            p = rev.get(ns, "ssnx" if ns == up.NS["xg"] else None)
            if p:
                known.setdefault(p, set()).add(l)
    works = {w["id"]: w for w in json.loads((ROOT / "explorer/data/works.json").read_text(encoding="utf-8"))["works"]}
    by_text = {w["text_item"]: w for w in works.values() if w.get("text_item")}
    need = set()
    rows = {}
    per_work = []
    for item, lst in names["by_work"].items():
        for p, l, k, n, *_ in lst:
            if k not in shown:
                continue
            key = (k, f"{p}:{l}")
            r = rows.setdefault(key, {"class": k, "written": f"{p}:{l}", "prefix": p, "local": l, "works": [], "occ": 0})
            r["works"].append(item)
            r["occ"] += n
            per_work.append({"class": k, "written": f"{p}:{l}", "prefix": p, "local": l, "item": item, "occ": n})
            need.add(item)
    bodies = {}
    with gzip.open(ROOT / "screening/bodies.jsonl.gz", "rt", encoding="utf-8") as f:
        for d in map(json.loads, f):
            if d["item"] in need:
                bodies[d["item"]] = d["body"]
    for r in rows.values():
        r["expected"] = expected_name(r["prefix"], r["local"], r["class"], known)
        r["counted"] = "yes" if r["class"] in errs else "no"
        ps = []
        for i in r["works"]:
            ps += passages(bodies.get(i, ""), r["prefix"], r["local"], n=1)
            if len(ps) >= 2:
                break
        r["passages"] = "\n".join(ps)
    for r in rows.values():
        r["links"] = [(i, work_links(works.get(i) or by_text.get(i) or {"id": i})[1]) for i in r["works"]]
    for x in per_work:
        w = works.get(x["item"]) or by_text.get(x["item"]) or {"id": x["item"]}
        x["title"] = (w.get("title") or "")[:120]
        x["year"] = w.get("year")
        x["link"], x["explorer"] = work_links(w)
        x["passages"] = "\n".join(passages(bodies.get(x["item"], ""), x["prefix"], x["local"], n=2))
        x["expected"] = rows[(x["class"], x["written"])]["expected"]
    order = {k: i for i, k in enumerate(sorted(shown, key=lambda k: (k not in errs, k)))}
    rows = sorted(rows.values(), key=lambda r: (order[r["class"]], -len(r["works"]), -r["occ"], r["written"]))
    per_work.sort(key=lambda x: (order[x["class"]], x["written"], x["item"]))
    return rows, per_work, names


# ---------------------------------------------------------------- facts

def match(w, f):
    if "all" in f:
        return all(match(w, g) for g in f["all"])
    if "any" in f:
        return any(match(w, g) for g in f["any"])
    if "not" in f:
        return not match(w, f["not"])
    v = w.get(f["field"])
    if "eq" in f:
        return v == f["eq"]
    if "ne" in f:
        return v != f["ne"]
    if "in" in f:
        return v in f["in"]
    if "has" in f:
        return f["has"] in (v or [])
    raise ValueError(f)


def fact_rows():
    import model_code as mc
    works = json.loads((ROOT / "explorer/data/works.json").read_text(encoding="utf-8"))["works"]
    figs = {f["key"]: f for f in json.loads((ROOT / "explorer/data/figures.json").read_text(encoding="utf-8"))["figures"]}
    questions = mc.codebook()
    cfg = mc.config()
    raw = {}
    for name in ("sonnet", "opus"):
        mid = cfg["checks"][name]["model"]["id"]
        raw[mid] = mc.answers_of(mid, questions)
    pats = {}
    with open(ROOT / "screening/pattern-recommendations.jsonl", encoding="utf-8") as f:
        for r in map(json.loads, f):
            pats[(r["item"], r["question"].split(".", 1)[1])] = r
    facts, checks = [], []
    for fid, statement, sel, question, k in FACTS:
        if "figures" in sel:
            pool = sorted({w["id"] for key in sel["figures"] for w in works if "filter" in figs.get(key, {}) and match(w, figs[key]["filter"])})
            src = ", ".join(sel["figures"])
        else:
            q, val = sel["pattern"]
            pool = sorted(w["id"] for w in works if val in (w.get("patterns") or {}).get(q, []))
            src = f"pattern {q} = {val}"
        sample = seeded(fid, pool)[:k]
        facts.append({"fact": fid, "statement": statement, "selection": src, "works": len(pool), "sample": len(sample)})
        byid = {w["id"]: w for w in works}
        for i in sample:
            w = byid[i]
            ti = w.get("text_item") or i
            link, explorer = work_links(w)
            if question:
                a = raw.get(w.get("coded_by"), {}).get(ti, {}).get(question, {})
                value = a.get("value")
                value = ", ".join(map(str, value)) if isinstance(value, list) else value
                if question == "engagement":
                    value = w.get("engagement")
                just, ev = a.get("justification", ""), a.get("evidence", [])
                model = w.get("coded_by")
            else:
                q, val = sel["pattern"]
                r = pats.get((ti, q)) or pats.get((i, q)) or {}
                value = ", ".join(r.get("value")) if isinstance(r.get("value"), list) else r.get("value")
                just, ev = r.get("justification", ""), r.get("evidence", [])
                model = (r.get("version") or "").split(" ")[0]
            checks.append({"fact": fid, "statement": statement, "item": i, "title": (w.get("title") or "")[:140],
                           "year": w.get("year"), "link": link, "explorer": explorer, "model": model,
                           "value": value or "", "justification": just,
                           "evidence": "\n".join(f"“{e}”" for e in ev)})
    return facts, checks


def model_answers_both():
    """{model id: {item: answers}} for Sonnet and Opus, and the id of each."""
    import model_code as mc
    questions, cfg = mc.codebook(), mc.config()
    ids = {name: cfg["checks"][name]["model"]["id"] for name in ("sonnet", "opus")}
    return {mid: mc.answers_of(mid, questions) for mid in ids.values()}, ids


USE = {"E3", "E4", "E5"}
BLIND_N = 40


def blind_rows():
    """A blind, recall-oriented sample (the third ESWC review, 2026-11-15): works of strata A, B
    and D coded from their full text by both models, drawn by a seeded hash whatever their code;
    the reader codes engagement and version without seeing any code (no link to the explorer,
    which shows them)."""
    works = json.loads((ROOT / "explorer/data/works.json").read_text(encoding="utf-8"))["works"]
    raw, ids = model_answers_both()
    pool = [w for w in works if w["stratum"] in ("A", "B", "D") and w.get("basis") == "full text"
            and not w.get("not_the_work") and all((w.get("text_item") or w["id"]) in raw[m] for m in ids.values())]
    rows = []
    for w in seeded("blind-2026-11-15", [x["id"] for x in pool])[:BLIND_N]:
        x = next(v for v in pool if v["id"] == w)
        link, _ = work_links(x)
        rows.append({"item": w, "title": (x.get("title") or "")[:160], "year": x.get("year"), "link": link,
                     "_links": {"item": link} if link else {}})
    return rows


def proxy_engagement(item, raw, ids, kept):
    """HYPOTHETICAL stand-in for the reader's blind code: the other model's code."""
    other = ids["sonnet"] if kept == ids["opus"] else ids["opus"]
    a = raw[other].get(item, {})
    return (a.get("engagement") or {}).get("value"), (a.get("version_used") or {}).get("value")


def proxy_facts():
    """HYPOTHETICAL verdicts of the fact checks from the other coder (see read --assume)."""
    import glob
    facts, checks = fact_rows()
    works = {w["id"]: w for w in json.loads((ROOT / "explorer/data/works.json").read_text(encoding="utf-8"))["works"]}
    raw, ids = model_answers_both()
    pc = json.loads((RESULTS / "pattern-coding.json").read_text(encoding="utf-8"))
    second = {}
    for path in sorted(glob.glob(str(ROOT / f"raw/{pc['stamp']}-patterns-coded-R*.jsonl"))):
        for line in open(path, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                second[r["item"]] = r
    spec = {fid: (sel, q) for fid, _, sel, q, _ in FACTS}
    out = {}
    for c in checks:
        w = works.get(c["item"], {})
        ti = w.get("text_item") or c["item"]
        sel, q = spec[c["fact"]]
        verdict = None
        if q:
            eng, ver = proxy_engagement(ti, raw, ids, w.get("coded_by"))
            other = ids["sonnet"] if w.get("coded_by") == ids["opus"] else ids["opus"]
            if eng:
                if c["fact"] == "eng-use":
                    verdict = "right" if eng in USE else "wrong"
                elif c["fact"] == "eng-no-use":
                    verdict = "right" if eng not in USE else "wrong"
                elif c["fact"] == "ver-2017" and ver:
                    verdict = "right" if ver == "sosa-ssn-2017" else "wrong"
                elif c["fact"] == "ver-xg" and ver:
                    verdict = "right" if ver == "ssn-xg" else "wrong"
                elif c["fact"] == "errors":
                    errs = (raw[other].get(ti, {}).get("errors") or {}).get("value")
                    if isinstance(errs, list):
                        verdict = "right" if errs else "wrong"
        else:
            qq, val = sel["pattern"]
            r2 = second.get(ti) or second.get(c["item"])
            if r2:
                vals = set(r2["answers"].get(qq, {}).get("values") or ["not-shown"])
                verdict = "right" if val in vals or vals == {"not-shown"} else "wrong"
        out[(c["fact"], c["item"])] = verdict or "right"
    return out


def pattern_runs():
    """(stamp, first coding, second coding) of the modelling choices, by text item."""
    import glob
    stamp = json.loads((RESULTS / "pattern-coding.json").read_text(encoding="utf-8"))["stamp"]

    def runs(pattern):
        out = {}
        for path in sorted(glob.glob(str(ROOT / f"raw/{stamp}-patterns-coded-{pattern}.jsonl"))):
            for line in open(path, encoding="utf-8"):
                if line.strip():
                    r = json.loads(line)
                    out[r["item"]] = r
        return out
    return stamp, runs("[0-9]*"), runs("R*")


def vals(answer):
    return set((answer or {}).get("values") or ["not-shown"])


def patterns_blind_rows():
    """The 50 works of the blind coding of the modelling choices, with the excerpts the agents saw
    (screening/patterns/STAMP/, private: they quote the full texts) and no code."""
    stamp, first, second = pattern_runs()
    excerpts = {}
    for path in sorted((ROOT / f"screening/patterns/{stamp}").glob("batch-*.jsonl")):
        for line in open(path, encoding="utf-8"):
            if line.strip():
                d = json.loads(line)
                excerpts[d["item"]] = d
    works = {w["id"]: w for w in json.loads((ROOT / "explorer/data/works.json").read_text(encoding="utf-8"))["works"]}
    by_text = {w["text_item"]: w for w in works.values() if w.get("text_item")}
    pool = [i for i in first if i in second and i in excerpts
            and any(vals(first[i]["answers"].get(q)) != {"not-shown"} for q, _, _ in PBLIND.values())]
    rows = []
    for i in seeded(PBLIND_SEED, pool)[:PBLIND_N]:
        w = works.get(i) or by_text.get(i) or {"id": i}
        link, _ = work_links(w) if w.get("id", "").startswith("openalex:") or w.get("doi") else ("", "")
        rows.append({"Item": i, "Title": (w.get("title") or excerpts[i].get("title") or "")[:160],
                     "Year": str(w.get("year") or ""), "Excerpts": excerpts[i]["excerpts"], "Work": link})
    return rows, len(pool)


def patterns_blind(args):
    rows, pool = patterns_blind_rows()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "patterns-blind.json"
    path.write_text(json.dumps({"seed": PBLIND_SEED, "pool": pool, "rows": rows}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{path.relative_to(ROOT)}: {len(rows)} works (not versioned: the excerpts quote the full texts)")


def patterns_adjudicate_rows():
    """The choices of the blind coding where the reader's code differs from the kept code
    (Maxime, 2026-12-13): his blind code, both agents' codes with their notes and quotations,
    and the excerpts; he gives the right value. A question he left blank is not adjudicated."""
    from validation_store import load, overlay
    _, first, second = pattern_runs()
    pb = overlay("patterns_blind", read_sheet(OUT / "patterns-blind.json", "rows"), load())
    rows = []
    for r in pb:
        if r.get("Status") != "done":
            continue
        for field, (q, _, _) in PBLIND.items():
            if not r.get(field):
                continue
            a1 = first.get(r["Item"], {}).get("answers", {}).get(q) or {}
            a2 = second.get(r["Item"], {}).get("answers", {}).get(q) or {}
            human, kept = set(r[field].split(", ")), vals(a1)
            if human == kept:
                continue
            rows.append({"Item": r["Item"], "Question": field, "Title": r["Title"], "Year": r["Year"],
                         "Work": r.get("Work", ""), "Your blind code": r[field],
                         "Your blind comment": r.get("Comment") or "",
                         "First coder": ", ".join(sorted(kept)), "First note": a1.get("note", ""),
                         "First quotations": "\n".join(f"“{e}”" for e in a1.get("quotes", [])),
                         "Second coder": ", ".join(sorted(vals(a2))), "Second note": a2.get("note", ""),
                         "Second quotations": "\n".join(f"“{e}”" for e in a2.get("quotes", [])),
                         "Excerpts": r["Excerpts"]})
    return rows


def patterns_adjudicate(args):
    rows = patterns_adjudicate_rows()
    path = OUT / "patterns-adjudicate.json"
    path.write_text(json.dumps({"rows": rows}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{path.relative_to(ROOT)}: {len(rows)} choices (not versioned: the excerpts quote the full texts)")


def disagreement_rows():
    """The strong disagreements of the two pattern coders (Maxime, 2026-11-15: he gives the
    ground truth): works coded twice where both coders see the choice and give disjoint values."""
    import glob
    pc = json.loads((RESULTS / "pattern-coding.json").read_text(encoding="utf-8"))
    stamp = pc["stamp"]
    works = {w["id"]: w for w in json.loads((ROOT / "explorer/data/works.json").read_text(encoding="utf-8"))["works"]}
    by_text = {w["text_item"]: w for w in works.values() if w.get("text_item")}

    def runs(pattern):
        out = {}
        for path in sorted(glob.glob(str(ROOT / f"raw/{stamp}-patterns-coded-{pattern}.jsonl"))):
            for line in open(path, encoding="utf-8"):
                if line.strip():
                    r = json.loads(line)
                    out[r["item"]] = r
        return out
    first, second = runs("[0-9]*"), runs("R*")
    rows = []
    for item, r2 in sorted(second.items()):
        r1 = first.get(item)
        if not r1:
            continue
        for q, a2 in r2["answers"].items():
            if q == "other":
                continue
            a1 = r1["answers"].get(q, {})
            x, y = set(a1.get("values") or ["not-shown"]), set(a2.get("values") or ["not-shown"])
            if x != {"not-shown"} and y != {"not-shown"} and not (x & y):
                w = works.get(item) or by_text.get(item) or {"id": item}
                link, explorer = work_links(w)
                rows.append({"item": item, "question": q, "title": (w.get("title") or "")[:140], "year": w.get("year"),
                             "first": ", ".join(sorted(x)), "second": ", ".join(sorted(y)),
                             "first_note": a1.get("note", ""), "second_note": a2.get("note", ""),
                             "first_quotes": "\n".join(f"“{e}”" for e in a1.get("quotes", [])),
                             "second_quotes": "\n".join(f"“{e}”" for e in a2.get("quotes", [])),
                             "link": link, "explorer": explorer, "_links": {"item": explorer}})
    return rows


# ---------------------------------------------------------------- workbooks

def previous_answers(path, sheets):
    """The reader's columns (yellow) of a workbook already written, by sheet and row identity,
    so that a new version keeps what was filled in."""
    if not path.exists():
        return {}
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    out = {}
    for title, cols, _, _, ident in sheets:
        if title not in wb.sheetnames:
            continue
        it = wb[title].iter_rows(values_only=True)
        head = [str(h) for h in next(it)]
        mine = [n for n, k, _ in cols if k is None and n in head]
        for r in it:
            d = dict(zip(head, r))
            vals = {n: d.get(n) for n in mine if d.get(n) not in (None, "")}
            if vals:
                out[(title, tuple(str(d.get(n) or "") for n in ident))] = vals
    return out


def write_book(path, sheets, readme):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook()
    ws = wb.active
    ws.title = "Read me"
    for line in readme:
        ws.append([line])
    ws.column_dimensions["A"].width = 120
    for c in ws["A"]:
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws["A1"].font = Font(bold=True, size=13)
    fill = PatternFill("solid", fgColor="FFF2CC")
    kept = previous_answers(path, sheets)
    carried = 0
    for title, cols, rows, verdicts, ident in sheets:
        s = wb.create_sheet(title)
        s.append([c for c, _, _ in cols])
        for c in s[1]:
            c.font = Font(bold=True)
            c.alignment = Alignment(wrap_text=True, vertical="top")
        from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
        keymap = {name: key for name, key, _ in cols}
        for r in rows:
            old = kept.get((title, tuple(str(r.get(keymap[n]) or "") for n in ident)), {})
            carried += bool(old)
            vals = [r.get(key, "") if key else old.get(name, "") for name, key, _ in cols]
            s.append([ILLEGAL_CHARACTERS_RE.sub("", v) if isinstance(v, str) else v for v in vals])
            for j, (name, key, _) in enumerate(cols, 1):  # an item or a work shown as a link
                url = (r.get("_links") or {}).get(key)
                if url:
                    c = s.cell(row=s.max_row, column=j)
                    c.hyperlink = url
                    c.style = "Hyperlink"
        for j, (name, key, width) in enumerate(cols, 1):
            letter = s.cell(row=1, column=j).column_letter
            s.column_dimensions[letter].width = width
            for row in s.iter_rows(min_row=2, min_col=j, max_col=j):
                for c in row:
                    c.alignment = Alignment(wrap_text=True, vertical="top")
                    if key is None:
                        c.fill = fill
                    if isinstance(c.value, str) and c.value.startswith("https://"):
                        c.hyperlink = c.value
                        c.style = "Hyperlink"
                        c.alignment = Alignment(wrap_text=True, vertical="top")
        s.freeze_panes = "A2"
        s.auto_filter.ref = s.dimensions
        vcol = next(j for j, (n, _, _) in enumerate(cols, 1) if n.startswith("Your verdict"))
        letter = s.cell(row=1, column=vcol).column_letter
        dv = DataValidation(type="list", formula1='"' + ",".join(verdicts) + '"', allow_blank=True)
        s.add_data_validation(dv)
        dv.add(f"{letter}2:{letter}{max(2, len(rows) + 1)}")
    if (path.parent / f".~lock.{path.name}#").exists():  # open in LibreOffice: do not write under it
        path = path.with_suffix(".new.xlsx")
    elif path.exists():
        import shutil
        shutil.copy2(path, path.with_name(f"{path.stem}.bak-{datetime.datetime.now():%Y%m%dT%H%M%S}.xlsx"))
    wb.save(path)
    print(f"{path}: {carried} rows keep what was filled in")
    return path


def sheets(args):
    OUT.mkdir(exist_ok=True)
    rows, per_work, names = names_rows()
    nmax = max((len(r["works"]) for r in rows), default=0)
    for r in rows:
        r["n_works"] = len(r["works"])
        r["_links"] = {}
        for k, (i, url) in enumerate(r["links"], 1):
            r[f"w{k}"] = i
            r["_links"][f"w{k}"] = url
    for x in per_work:
        x["_links"] = {"item": x["explorer"]}
    stamp = datetime.date.today().isoformat()
    readme = [
        "Names of SOSA/SSN that the script classes as errors: human check",
        f"Written by slr/scripts/human_validation.py on {stamp}, from results/usage-patterns.json "
        f"({names['works_writing_names']} full texts write a prefixed name of SOSA/SSN, "
        f"{names['works_with_a_name_error']} of them at least one that the script classes as an error).",
        "",
        "Sheet 'By name': one row per class and written name. Fill the yellow columns:",
        "  - Your verdict: error / not an error: PDF extraction artefact (a word cut or glued by the extraction) / "
        "not an error: other (say why) / unsure.",
        "  - Expected name: correct the script's guess if it is wrong.",
        "The verdict applies to every work that writes the name. If it depends on the work, leave it empty and "
        "give one verdict per work in the sheet 'By work' (a verdict there wins over the one of 'By name').",
        "'Counted as error' says whether the class counts in the headline figure (Table 2); plurals do not.",
        "Passages are copied from the full texts: this file is not versioned and must not be shared.",
        "When done: ~/.venvs/sosa-article/bin/python -I scripts/human_validation.py read",
    ]
    cols = [("Class", "class", 26), ("Written name", "written", 30), ("Expected name (script)", "expected", 32),
            ("Works", "n_works", 7), ("Occurrences", "occ", 11), ("Counted as error", "counted", 10),
            ("Passages (first works)", "passages", 70), ("Your verdict", None, 22), ("Expected name (corrected)", None, 26),
            ("Comment", None, 30)] + [(f"Work {k}", f"w{k}", 22) for k in range(1, nmax + 1)]
    wcols = [("Class", "class", 24), ("Written name", "written", 28), ("Expected name (script)", "expected", 28),
             ("Item", "item", 22), ("Title", "title", 40), ("Year", "year", 6), ("Occurrences", "occ", 10),
             ("Passages", "passages", 70), ("Your verdict", None, 22), ("Comment", None, 30),
             ("Work", "link", 28), ("Explorer", "explorer", 28)]
    p1 = write_book(OUT / "names.xlsx", [("By name", cols, rows, NAME_VERDICTS, ("Class", "Written name")),
                                         ("By work", wcols, per_work, NAME_VERDICTS, ("Class", "Written name", "Item"))], readme)

    facts, checks = fact_rows()
    for c in checks:
        c["_links"] = {"item": c["explorer"]}
    readme = [
        "Main facts of the papers that rest on model codes: targeted human check",
        f"Written by slr/scripts/human_validation.py on {stamp}, from the explorer data (explorer/data/works.json, "
        "figures.json) and the models' answers.",
        "",
        "Sheet 'Facts': each fact, the number of works it counts, and the sample checked (drawn by a seeded hash).",
        "Sheet 'Checks': one row per sampled work: the code the model gave, its justification and quotations, a link "
        "to the work and to its page in the explorer. Fill the yellow columns:",
        "  - Your verdict: right / wrong / partly right / unsure, for the statement of the fact on that work.",
        "  - Right value: if wrong, the value you would code.",
        "Read the work (or its passages) as needed: the quotations show what the model saw, not all the text.",
        f"About {len(checks)} checks; at one to two minutes each, two to four hours.",
        "Quotations are copied from the full texts: this file is not versioned and must not be shared.",
        "When done: ~/.venvs/sosa-article/bin/python -I scripts/human_validation.py read",
    ]
    fcols = [("Fact", "fact", 24), ("Statement", "statement", 60), ("Selection", "selection", 40),
             ("Works counted", "works", 10), ("Sample", "sample", 8), ("Your verdict (not used)", None, 4)]
    ccols = [("Fact", "fact", 22), ("Statement", "statement", 40), ("Item", "item", 22), ("Title", "title", 40),
             ("Year", "year", 6), ("Model", "model", 16), ("Code", "value", 18), ("Justification", "justification", 50),
             ("Quotations", "evidence", 70), ("Your verdict", None, 14), ("Right value", None, 18), ("Comment", None, 30),
             ("Work", "link", 28), ("Explorer", "explorer", 28)]
    dis = disagreement_rows()
    readme += ["", f"Sheet 'Disagreements': the {len(dis)} modelling choices where the two coders both see the choice "
               "and give disjoint values; give the right value(s) (one of the two, both, another value of the codebook, "
               "or not-shown). Codebook: protocol/patterns-codebook.md."]
    dcols = [("Item", "item", 22), ("Question", "question", 18), ("Title", "title", 36), ("Year", "year", 6),
             ("First coder", "first", 18), ("Second coder", "second", 18), ("Your verdict (right values)", None, 22),
             ("Comment", None, 26), ("First note", "first_note", 40), ("First quotations", "first_quotes", 50),
             ("Second note", "second_note", 40), ("Second quotations", "second_quotes", 50),
             ("Work", "link", 26), ("Explorer", "explorer", 26)]
    blind = blind_rows()
    readme += ["", f"Sheet 'Blind': {len(blind)} works drawn at random among those both models coded from the full "
               "text, whatever their code. No code is shown, and the link goes to the publisher, not to the explorer "
               "(which shows the codes). Give the engagement (E0 not about SOSA/SSN, E1 mentions it, E2 describes or "
               "compares it, E3 describes data with its terms, E4 reuses it in an ontology, E5 contributes to it) "
               "and the version used (ssn-xg, sosa-ssn-2017, ssn-2023, mixed, unknown) when E3 to E5. This measures "
               "the recall of the codes, which the other sheets do not."]
    bcols = [("Item", "item", 24), ("Title", "title", 60), ("Year", "year", 6), ("Your verdict (engagement)", None, 16),
             ("Version used", None, 16), ("Comment", None, 30)]
    p2 = write_book(OUT / "facts.xlsx", [("Facts", fcols, facts, ["-"], ("Fact",)),
                                         ("Blind", bcols, blind, ["E0", "E1", "E2", "E3", "E4", "E5"], ("Item",)),
                                         ("Checks", ccols, checks, FACT_VERDICTS, ("Fact", "Item")),
                                         ("Disagreements", dcols, dis, PATTERN_VERDICTS, ("Item", "Question"))], readme)
    # the size of the check, for the papers (macros \\slr{hvplan-...})
    from article_macros import num
    plan = {"names": num(len(rows)), "names-counted": num(sum(r["counted"] == "yes" for r in rows)),
            "name-work-rows": num(len(per_work)), "facts": num(len(facts)), "checks": num(len(checks)),
            "date": datetime.date.today().strftime("%-d %B %Y")}
    (RESULTS / "human-validation-plan.json").write_text(json.dumps({"macro_prefix": "hvplan", "macros": plan}, indent=1) + "\n", encoding="utf-8")
    print(f"{p1}: {len(rows)} names, {len(per_work)} name-work rows\n{p2}: {len(facts)} facts, {len(checks)} checks")


# ---------------------------------------------------------------- read back

def read_sheet(path, title):
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))["rows"] if path.exists() else []
    from openpyxl import load_workbook
    ws = load_workbook(path, read_only=True, data_only=True)[title]
    it = ws.iter_rows(values_only=True)
    head = [str(h) for h in next(it)]
    return [dict(zip(head, r)) for r in it if any(r)]


def wilson(k, n, z=1.96):
    if not n:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def read(args):
    from article_macros import num, pct
    from validation_store import PATH as decisions_path
    if args.from_json or (decisions_path.exists() and not args.from_workbooks):
        from validation_store import SHEETS, load, overlay
        state = load()
        names = {(filename, sheet): name for name, (filename, sheet, _, _) in SHEETS.items()}
        for name, (filename, title, _, _) in SHEETS.items():
            overlay(name, read_sheet(OUT / filename, title), state)

        def source_sheet(path, title):
            return overlay(names[(path.name, title)], read_sheet(path, title), state)
    else:
        source_sheet = read_sheet
    KEPT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.date.today().isoformat()
    M, out = {}, {"date": stamp}
    names_xlsx, facts_xlsx = OUT / "names.xlsx", OUT / "facts.xlsx"
    if names_xlsx.exists():
        by_name = source_sheet(names_xlsx, "By name")
        by_work = source_sheet(names_xlsx, "By work")
        with open(KEPT / "names.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["class", "written", "item", "verdict", "expected_corrected", "comment"])
            for r in by_name:
                if r.get("Your verdict") or r.get("Expected name (corrected)") or r.get("Comment"):
                    w.writerow([r["Class"], r["Written name"], "", r.get("Your verdict") or "", r.get("Expected name (corrected)") or "", r.get("Comment") or ""])
            for r in by_work:
                if r.get("Your verdict") or r.get("Comment"):
                    w.writerow([r["Class"], r["Written name"], r["Item"], r.get("Your verdict") or "", "", r.get("Comment") or ""])
    if (KEPT / "names.csv").exists():
        data = json.loads((RESULTS / "usage-patterns.json").read_text(encoding="utf-8"))["names"]
        errs = set(data["error_classes"])
        verdict = {}
        with open(KEPT / "names.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                verdict[(r["class"], r["written"], r["item"])] = r["verdict"]
        checked = confirmed = 0
        unchecked, works_unchecked = 0, set()  # no verdict yet (the works taken in later)
        works_conf, works_checked_all = set(), set()
        per_class = {}
        writers = 0
        for item, lst in data["by_work"].items():
            writers += 1
            any_unchecked = False
            for p, l, k, n, *_ in lst:
                if k not in errs:
                    continue
                v = verdict.get((k, f"{p}:{l}", item)) or verdict.get((k, f"{p}:{l}", ""), "")
                if not v and args.assume:
                    v = "error"  # HYPOTHETICAL: a name not yet checked counts as confirmed
                c = per_class.setdefault(k, {"names_checked": 0, "names_error": 0, "works_error": set()})
                if v and v != "unsure":
                    checked += 1
                    c["names_checked"] += 1
                    if v == "error":
                        confirmed += 1
                        c["names_error"] += 1
                        c["works_error"].add(item)
                        works_conf.add(item)
                else:
                    any_unchecked = True
                    if not v:
                        unchecked += 1
                        works_unchecked.add(item)
            if not any_unchecked:
                works_checked_all.add(item)
        M["names-checked"] = num(checked)
        M["names-confirmed"] = num(confirmed)
        M["names-unchecked"] = num(unchecked)
        M["names-unchecked-works"] = num(len(works_unchecked))
        M["names-confirmed-pct"] = pct(confirmed, checked, 0) if checked else "--"
        # the false positives of the script: names it classes as errors that are not errors
        M["names-false"] = num(checked - confirmed)
        M["names-false-pct"] = pct(checked - confirmed, checked, 0) if checked else "--"
        M["name-error-works"] = num(len(works_conf))
        M["name-error-pct"] = pct(len(works_conf), writers, 0)
        for k, c in per_class.items():
            M[f"names-{slug(k)}-works"] = num(len(c["works_error"]))
            M[f"names-{slug(k)}-precision-pct"] = pct(c["names_error"], c["names_checked"], 0) if c["names_checked"] else "--"
        out["names"] = {"checked": checked, "confirmed": confirmed, "unchecked": unchecked,
                        "works_unchecked": sorted(works_unchecked), "works_with_confirmed_error": sorted(works_conf),
                        "classes": {k: {**{a: b for a, b in c.items() if a != "works_error"}, "works_error": len(c["works_error"])} for k, c in per_class.items()}}
    if facts_xlsx.exists():
        rows = source_sheet(facts_xlsx, "Checks")
        with open(KEPT / "facts.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["fact", "item", "verdict", "right_value", "comment"])
            for r in rows:
                if r.get("Your verdict") or r.get("Right value") or r.get("Comment"):
                    w.writerow([r["Fact"], r["Item"], r.get("Your verdict") or "", r.get("Right value") or "", r.get("Comment") or ""])
    if (KEPT / "facts.csv").exists() or args.assume:
        per = {}
        given = {}
        if (KEPT / "facts.csv").exists():
            with open(KEPT / "facts.csv", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    given[(r["fact"], r["item"])] = r["verdict"]
        if args.assume:
            # HYPOTHETICAL: a check not yet made takes the verdict of the other coder where one
            # exists (the other model for engagement, version and errors; the second pattern
            # coder for the modelling choices), else counts as right
            proxy = proxy_facts()
            for r in source_sheet(facts_xlsx, "Checks"):
                k = (r["Fact"], r["Item"])
                given[k] = given.get(k) or proxy.get(k, "right")
        for (fact, _), v in given.items():
            if v in ("right", "wrong", "partly right"):
                c = per.setdefault(fact, [0, 0])
                c[0] += 1
                c[1] += v == "right"
        tot = [sum(v[0] for v in per.values()), sum(v[1] for v in per.values())]
        M["facts-checked"] = num(tot[0])
        M["facts-right"] = num(tot[1])
        M["facts-right-pct"] = pct(tot[1], tot[0], 0) if tot[0] else "--"
        if tot[0]:
            lo, hi = wilson(tot[1], tot[0])
            M["facts-right-ci"] = f"{100 * lo:.0f}--{100 * hi:.0f}\\%"
            mins = sorted((k / n, fid) for fid, (n, k) in per.items())
            M["facts-lowest"] = mins[0][1]
            M["facts-lowest-pct"] = pct(per[mins[0][1]][1], per[mins[0][1]][0], 0)
            lows = [wilson(k, n)[0] for n, k in per.values()]
            M["facts-lower-bound-min"] = f"{100 * min(lows):.0f}\\%"
            M["facts-lower-bound-max"] = f"{100 * max(lows):.0f}\\%"
            M["facts-n-min"] = num(min(n for n, _ in per.values()))
            M["facts-n-max"] = num(max(n for n, _ in per.values()))
        for fid, (n, k) in per.items():
            M[f"fact-{fid}-checked"] = num(n)
            M[f"fact-{fid}-right"] = num(k)
            M[f"fact-{fid}-right-pct"] = pct(k, n, 0)
            lo, hi = wilson(k, n)
            M[f"fact-{fid}-right-ci"] = f"{100 * lo:.0f}--{100 * hi:.0f}\\%"
        out["facts"] = {fid: {"checked": n, "right": k} for fid, (n, k) in per.items()}
        # engagement: a code that is wrong may still be on the right side of the line between
        # use (E3-E5) and no use (E0-E2), which the shares of the papers rest on
        if (KEPT / "facts.csv").exists():
            side = [0, 0]
            with open(KEPT / "facts.csv", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    if r["fact"] not in ("eng-use", "eng-no-use") or r["verdict"] not in ("right", "wrong", "partly right"):
                        continue
                    side[0] += 1
                    use = r["fact"] == "eng-use"
                    side[1] += r["verdict"] == "right" or (r["right_value"] in USE) == use
            M["facts-use-side-checked"] = num(side[0])
            M["facts-use-side-right"] = num(side[1])
        # the engagement checks alone (use and no use), and the version checks alone
        for key, fids in (("eng", ("eng-use", "eng-no-use")), ("ver", ("ver-2017", "ver-xg"))):
            sel = [per[f] for f in fids if f in per]
            if sel:
                n, k = sum(x[0] for x in sel), sum(x[1] for x in sel)
                lo, hi = wilson(k, n)
                M[f"facts-{key}-checked"] = num(n)
                M[f"facts-{key}-right"] = num(k)
                M[f"facts-{key}-right-ci"] = f"{100 * lo:.0f}--{100 * hi:.0f}\\%"
    if facts_xlsx.exists():
        # the blind sample: agreement of the reader (or, HYPOTHETICAL, of the other model) with
        # the code the observatory keeps, and the recall of the works that use SOSA/SSN
        try:
            brows = source_sheet(facts_xlsx, "Blind")
        except KeyError:
            brows = []
        works = {w["id"]: w for w in json.loads((ROOT / "explorer/data/works.json").read_text(encoding="utf-8"))["works"]}
        with open(KEPT / "blind.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["item", "engagement", "version_used", "comment"])
            for r in brows:
                if r.get("Your verdict (engagement)"):
                    w.writerow([r["Item"], r["Your verdict (engagement)"], r.get("Version used") or "", r.get("Comment") or ""])
        pairs = []
        raw = ids = None
        for r in brows:
            item = r["Item"]
            v = r.get("Your verdict (engagement)")
            if not v and args.assume:
                if raw is None:
                    raw, ids = model_answers_both()
                x = works.get(item, {})
                v, _ = proxy_engagement(x.get("text_item") or item, raw, ids, x.get("coded_by"))
            kept = works.get(item, {}).get("engagement")
            if v and kept:
                pairs.append((kept, v))
        if pairs:
            import model_code as mc
            levels = ["E0", "E1", "E2", "E3", "E4", "E5"]
            n = len(pairs)
            human_use = [p for p in pairs if p[1] in USE]
            kept_use = [p for p in pairs if p[0] in USE]
            M["blind-n"] = num(n)
            M["blind-same"] = num(sum(a == b for a, b in pairs))
            M["blind-wkappa"] = f"{mc.weighted_kappa(pairs, levels):.2f}"
            # 95 % bootstrap interval, as for the two LLMs (model_code.py compare)
            ci = mc.kappa_ci(pairs, stat=lambda pr: mc.weighted_kappa(pr, levels))
            if ci:
                M["blind-wkappa-ci"] = f"{ci[0]:.2f}--{ci[1]:.2f}"
            M["blind-use-agree-pct"] = pct(sum((a in USE) == (b in USE) for a, b in pairs), n, 0)
            M["blind-users"] = num(len(human_use))
            M["blind-recall"] = num(sum(a in USE for a, _ in human_use))
            M["blind-recall-pct"] = pct(sum(a in USE for a, _ in human_use), len(human_use), 0) if human_use else "--"
            M["blind-precision-pct"] = pct(sum(b in USE for _, b in kept_use), len(kept_use), 0) if kept_use else "--"
            out["blind"] = {"n": n, "pairs": pairs}
        try:
            rows = source_sheet(facts_xlsx, "Disagreements")
        except KeyError:
            rows = []
        given = [r for r in rows if r.get("Your verdict (right values)")]
        with open(KEPT / "patterns.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["item", "question", "first", "second", "verdict", "comment"])
            for r in given:
                w.writerow([r["Item"], r["Question"], r["First coder"], r["Second coder"], r["Your verdict (right values)"], r.get("Comment") or ""])
        c = collections.Counter(r["Your verdict (right values)"] for r in given)
        M["disagreements"] = num(len(rows))
        M["disagreements-settled"] = num(len(given))
        M["disagreements-first-right"] = num(c.get("first coder", 0) + c.get("both", 0))
        M["disagreements-first-only"] = num(c.get("first coder", 0))
        M["disagreements-both"] = num(c.get("both", 0))
        M["disagreements-second-only"] = num(c.get("second coder", 0))
        M["disagreements-neither"] = num(c.get("other (comment)", 0) + c.get("not-shown", 0))
        # one code right, the other wrong; and the disagreements on the two individuals
        # questions, which led to the blind coding (Maxime, 2026-12-13)
        M["disagreements-one-right"] = num(c.get("first coder", 0) + c.get("second coder", 0))
        M["disagreements-individuals"] = num(sum(r["Question"] in ("property_individuals", "system_individuals")
                                                 for r in rows))
        # the cause of each disagreement, as the reader gave it (screening/human-validation/
        # disagreement-causes.csv, written by hand from his comments; Maxime, 2026-12-13): a
        # disagreement with no cause listed is genuine (an agent erred on a clear case)
        causes_path = KEPT / "disagreement-causes.csv"
        if causes_path.exists():
            with open(causes_path, encoding="utf-8") as f:
                causes = {(r["item"], r["question"]): r["cause"] for r in csv.DictReader(f)}
            keys = {(r["Item"], r["Question"]) for r in rows}
            unknown = set(causes) - keys
            if unknown:
                raise SystemExit(f"disagreement-causes.csv: not among the disagreements: {sorted(unknown)}")
            M["disagreements-codebook"] = num(sum(c_ == "codebook" for c_ in causes.values()))
            M["disagreements-ambiguous"] = num(sum(c_ == "ambiguous work" for c_ in causes.values()))
            M["disagreements-not-genuine"] = num(len(causes))
            M["disagreements-genuine"] = num(len(rows) - len(causes))
        out["disagreements"] = {"n": len(rows), "settled": len(given), "verdicts": dict(c)}
    # the blind coding of the modelling choices: agreement of the reader with the code kept
    # (the first agent), on the works where one of them sees the choice; HYPOTHETICAL
    # (--assume): a work not yet coded takes the second agent's code
    pb_path = OUT / "patterns-blind.json"
    if pb_path.exists():
        from pattern_coding import ac1
        prow = source_sheet(pb_path, "rows")
        _, first, second = pattern_runs()
        with open(KEPT / "patterns-blind.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["item"] + [q for q, _, _ in PBLIND.values()] + ["comment"])
            for r in prow:
                if r.get("Status") == "done":
                    w.writerow([r["Item"]] + [r.get(field) or "" for field in PBLIND] + [r.get("Comment") or ""])
        done = [r for r in prow if r.get("Status") == "done"]
        M["pblind-n"] = num(len(prow))
        M["pblind-pool"] = num(json.loads(pb_path.read_text(encoding="utf-8")).get("pool", 0))
        M["pblind-done"] = num(len(done))
        acs, out["patterns_blind"] = [], {}
        for field, (q, _, _) in PBLIND.items():
            pairs = []
            for r in prow:
                if r.get("Status") == "done":
                    if not r.get(field):
                        continue  # left blank (work not accessible, unclear): no answer, not not-shown
                    human = set(r[field].split(", "))
                elif args.assume:
                    human = vals(second.get(r["Item"], {}).get("answers", {}).get(q))
                else:
                    continue
                kept = vals(first.get(r["Item"], {}).get("answers", {}).get(q))
                if human != {"not-shown"} or kept != {"not-shown"}:
                    pairs.append((", ".join(sorted(kept)), ", ".join(sorted(human))))
            qk = q.replace("_", "-")
            # on the same works: the two agents with each other, and the blind code with the
            # second agent (Maxime, 2026-12-13: the agents agree better with each other than
            # with a quick blind reading)
            agents, blind2 = [], []
            for r in prow:
                if r.get("Status") != "done" or not r.get(field):
                    continue
                k1 = ", ".join(sorted(vals(first.get(r["Item"], {}).get("answers", {}).get(q))))
                k2 = ", ".join(sorted(vals(second.get(r["Item"], {}).get("answers", {}).get(q))))
                hb = ", ".join(sorted(r[field].split(", ")))
                if k1 != "not-shown" or k2 != "not-shown":
                    agents.append((k1, k2))
                if hb != "not-shown" or k2 != "not-shown":
                    blind2.append((k2, hb))
            for key, pp in (("agents", agents), ("second", blind2)):
                a = ac1(pp) if pp else None
                if a is not None:
                    M[f"pblind-{qk}-{key}-n"] = num(len(pp))
                    M[f"pblind-{qk}-{key}-ac1"] = f"{a:.2f}"
            M[f"pblind-{qk}-n"] = num(len(pairs))
            if pairs:
                a1 = ac1(pairs)
                M[f"pblind-{qk}-same-pct"] = pct(sum(x == y for x, y in pairs), len(pairs), 0)
                if a1 is not None:
                    M[f"pblind-{qk}-ac1"] = f"{a1:.2f}"
                    acs.append((a1, q.replace("_", " ")))
            out["patterns_blind"][q] = {"n": len(pairs), "pairs": pairs}
        if acs:
            M["pblind-ac1-min"], M["pblind-ac1-max"] = f"{min(acs)[0]:.2f}", f"{max(acs)[0]:.2f}"
            M["pblind-ac1-min-question"], M["pblind-ac1-max-question"] = min(acs)[1], max(acs)[1]
        # the adjudication of the choices where the blind code differs from the kept code: who
        # is right, and the share of the 50 works where the kept code is right (a choice where
        # the reader and the kept code agree counts as right; only where one of them shows it)
        pa_path = OUT / "patterns-adjudicate.json"
        if pa_path.exists():
            arows = [r for r in source_sheet(pa_path, "rows") if r.get("Right value")]
            with open(KEPT / "patterns-adjudicate.csv", "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                w.writerow(["item", "question", "blind", "kept", "second", "right", "comment"])
                for r in arows:
                    w.writerow([r["Item"], r["Question"], r["Your blind code"], r["First coder"],
                                r["Second coder"], r["Right value"], r.get("Comment") or ""])
            truth = {(r["Item"], r["Question"]): r["Right value"] for r in arows}
            settled = [r for r in arows if r["Right value"] != "unsure"]
            c = collections.Counter()
            for r in settled:
                v = r["Right value"]
                c["blind"] += v == r["Your blind code"]
                c["kept"] += v == r["First coder"]
                c["second"] += v == r["Second coder"]
                c["neither"] += v not in (r["Your blind code"], r["First coder"])
            M["pbadj-n"] = num(len(json.loads(pa_path.read_text(encoding="utf-8"))["rows"]))
            M["pbadj-settled"] = num(len(settled))
            M["pbadj-unsure"] = num(len(arows) - len(settled))
            M["pbadj-blind-right"] = num(c["blind"])
            M["pbadj-kept-right"] = num(c["kept"])
            M["pbadj-second-right"] = num(c["second"])
            M["pbadj-neither"] = num(c["neither"])
            out["patterns_adjudicate"] = {"n": len(arows), "settled": len(settled), "counts": dict(c)}
            all_rows = source_sheet(pa_path, "rows")
            for field, (q, _, _) in PBLIND.items():
                if any(r["Question"] == field and not r.get("Right value") for r in all_rows):
                    continue  # not all its disagreements adjudicated: no share yet
                right = n = 0
                for r in prow:
                    if r.get("Status") != "done" or not r.get(field):
                        continue
                    kept = ", ".join(sorted(vals(first.get(r["Item"], {}).get("answers", {}).get(q))))
                    t = truth.get((r["Item"], field), kept if r[field] == kept else None)
                    if t is None or t == "unsure" or (t == "not-shown" and kept == "not-shown"):
                        continue
                    n += 1
                    right += t == kept
                qk = q.replace("_", "-")
                # the reader's final code, after the second pass with the agents' codes in
                # view: his blind code where it is the kept code, else the value he settled
                for key, run in (("kept", first), ("second", second)):
                    fp = []
                    for r in prow:
                        if r.get("Status") != "done" or not r.get(field):
                            continue
                        k = ", ".join(sorted(vals(run.get(r["Item"], {}).get("answers", {}).get(q))))
                        k1 = ", ".join(sorted(vals(first.get(r["Item"], {}).get("answers", {}).get(q))))
                        hb = ", ".join(sorted(r[field].split(", ")))
                        fin = hb if hb == k1 else truth.get((r["Item"], field))
                        if fin in (None, "unsure") or (fin == "not-shown" and k == "not-shown"):
                            continue
                        fp.append((k, fin))
                    a = ac1(fp) if fp else None
                    if a is not None:
                        M[f"pbadj-{qk}-final-{key}-n"] = num(len(fp))
                        M[f"pbadj-{qk}-final-{key}-ac1"] = f"{a:.2f}"
                if n:
                    M[f"pbadj-{qk}-n"] = num(n)
                    M[f"pbadj-{qk}-kept-right"] = num(right)
                    M[f"pbadj-{qk}-kept-right-pct"] = pct(right, n, 0)
                    lo, hi = wilson(right, n)
                    M[f"pbadj-{qk}-kept-right-ci"] = f"{100 * lo:.0f}--{100 * hi:.0f}\\%"
    M["date"] = datetime.date.today().strftime("%-d %B %Y")
    out["hypothetical"] = bool(args.assume)
    if args.assume:
        out["note"] = ("HYPOTHETICAL (Maxime, 2026-11-15): the checks not yet made take the verdict of the other "
                       "coder where one exists (the other model, the second pattern coder), else count as right; "
                       "the blind sample takes the other model's code, the blind coding of the modelling choices the "
                       "second agent's; for a review of the paper before the human "
                       "check is done; rerun without --assume")
    (RESULTS / "human-validation.json").write_text(json.dumps({"macro_prefix": "hval", "macros": M, **out}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(M, indent=1, ensure_ascii=False))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sheets")
    sub.add_parser("patterns-blind", help="the 50 works of the blind coding of the modelling choices")
    sub.add_parser("patterns-adjudicate", help="the choices where the blind code differs from the kept code")
    r = sub.add_parser("read")
    r.add_argument("--assume", action="store_true",
                   help="HYPOTHETICAL: take every check not yet made as confirming the code (a review before the check)")
    sources = r.add_mutually_exclusive_group()
    sources.add_argument("--from-json", action="store_true",
                         help="require and read local web-app decisions.json")
    sources.add_argument("--from-workbooks", action="store_true",
                         help="read workbook answers even when web-app decisions exist")
    a = ap.parse_args(argv)
    {"sheets": sheets, "read": read, "patterns-blind": patterns_blind,
     "patterns-adjudicate": patterns_adjudicate}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
