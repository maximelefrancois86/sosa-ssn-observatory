"""The candidate corpus and its strata, shared by the scripts of this directory.

The scripts run with `python3 -I`, which leaves this directory out of `sys.path`; they
import this module after adding their own directory explicitly.
"""
import csv
import gzip
import json
import pathlib
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent

STRATA = {
    "A": "A: cites a 2017+ seed",
    "B": "B: lineage seeds only, 2018+",
    "C": "C: lineage seeds only, before 2018",
}


def load_corpus():
    with gzip.open(ROOT / "corpus/openalex-candidates.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def load_seeds():
    return tomllib.loads((ROOT / "protocol/seeds.toml").read_text(encoding="utf-8"))["seed"]


def seed_group(work, role):
    """'lineage only', 'lineage and 2017+' or '2017+ only', from the roles of the seeds cited."""
    roles = {role[s] for s in work["seeds"]}
    if roles <= {"lineage"}:
        return "lineage only"
    if "lineage" in roles:
        return "lineage and 2017+"
    return "2017+ only"


def stratum(work, role):
    """'A', 'B' or 'C' (pilotage review/101): A cites a 2017+ seed; B and C cite only the
    lineage, published from 2018 on (B) or before (C)."""
    if seed_group(work, role) != "lineage only":
        return "A"
    return "B" if (work["year"] or 0) >= 2018 else "C"


def wrong_texts():
    """(stamp, openalex) of the texts taken in for a work they are not
    (protocol/wrong-texts.toml): build_items.py skips them, and the work goes back to the
    download pages."""
    path = ROOT / "protocol/wrong-texts.toml"
    if not path.exists():
        return set()
    return {(t["run"], t["openalex"]) for t in tomllib.loads(path.read_text(encoding="utf-8")).get("text", [])}


# Duplicates (scripts/dedupe.py, corpus/duplicate-of.csv): one work, one kept record. Every
# analysis that counts works or items goes through these functions. An item `s2orc:N` is the
# full text of the Semantic Scholar record `s2:N` (the S2ORC corpus id is the Semantic Scholar
# corpus id); an item `openalex:W…` that of the OpenAlex record of that id.

_DUP = None


def _dup_rows():
    global _DUP
    if _DUP is None:
        path = ROOT / "corpus/duplicate-of.csv"
        _DUP = list(csv.DictReader(open(path, encoding="utf-8", newline=""))) if path.exists() else []
    return _DUP


def record_id(i):
    """The record an identifier names: `s2orc:N` -> `s2:N`; other ids unchanged."""
    return "s2:" + i[6:] if i.startswith("s2orc:") else i


def duplicate_of():
    """{record id: kept record id} for every record that is a duplicate or an alias of another
    (corpus/duplicate-of.csv); a record absent from it is its own kept record."""
    return {r["id"]: r["kept"] for r in _dup_rows() if r["id"] != r["kept"]}


def canonical(i):
    """The kept record of the work that an identifier (record or item) belongs to."""
    j = record_id(i)
    return _canon().get(j, j)


def _canon():
    global _CANON
    try:
        return _CANON
    except NameError:
        _CANON = duplicate_of()
        return _CANON


def merged_stratum(i, default=None):
    """The stratum of the merged work of an identifier when its work is in a cluster or an alias
    group (the kept record takes the seeds of every record of its cluster), else `default`."""
    global _MERGED
    try:
        _MERGED
    except NameError:
        _MERGED = {r["kept"]: r["stratum_merged"] for r in _dup_rows()}
    return _MERGED.get(canonical(i), default)


def _rank(i):
    global _RANK
    try:
        _RANK
    except NameError:
        _RANK = {r["id"]: int(r["rank"] or 0) for r in _dup_rows()}
    return _RANK.get(record_id(i), 0)


def one_per_work(ids, worse=None):
    """{kept record id: the identifier chosen} for identifiers (items or records) of works: of
    several identifiers of one work, the one with the smallest `worse(id)` (the caller's
    preference, e.g. a coding from the full text before one from the abstract), then the one of
    the kept record, then the record nearest it in the order of scripts/dedupe.py, then the
    record's own full text (an `openalex:` item of an OpenAlex record before its S2ORC text)."""
    groups = {}
    for i in ids:
        groups.setdefault(canonical(i), []).append(i)
    return {c: min(xs, key=lambda i: ((worse(i) if worse else 0), _rank(i), record_id(i) != c, i))
            for c, xs in groups.items()}


def merged_seeds(i):
    """The seeds the merged work of an identifier cites (all records of its cluster), or None
    when its work is in no cluster or alias group."""
    global _SEEDS
    try:
        _SEEDS
    except NameError:
        _SEEDS = {r["kept"]: r["seeds_merged"].split() for r in _dup_rows() if r["id"] == r["kept"]}
    return _SEEDS.get(canonical(i))


def duplicate_rows():
    """The lines of corpus/duplicate-of.csv (scripts/dedupe.py)."""
    return list(_dup_rows())
