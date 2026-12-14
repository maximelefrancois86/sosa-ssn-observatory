#!/usr/bin/env python3
"""Check a quotation of the SOSA/SSN Usage Observatory against its anchor in the public graph.

    python3 -I scripts/verify_quote.py "a quotation"                  # its length and SHA-256, and the
                                                                      # anchors of the graph that have them
    python3 -I scripts/verify_quote.py --quote-file q.txt             # the quotation read from a file
    python3 -I scripts/verify_quote.py --text work.txt "a quotation"  # also: where your text of the work holds it
    python3 -I scripts/verify_quote.py --text work.txt --work 10.1234/abcd   # every anchor of a work
                                                                      # (DOI, OpenAlex id or IRI of the graph),
                                                                      # looked for in your text of the work
    options: --graph PATH or URL (kg.ttl.gz, kg.ttl or kg.nt; default: the public build of this
             repository, explorer/build/public/data/kg.ttl.gz, else explorer/data/kg.ttl.gz), --show

The public graph does not publish the quotations of the works (the codes quote them as
evidence): each quotation is a `slr:QuoteAnchor`, with the work it is quoted from
(`oa:hasSource`), the length (`slr:quoteLength`) and the SHA-256 (`slr:quoteSha256`) of the
quotation once normalised, and, when the observatory finds it in its own text of the work, its
position there (`oa:hasSelector`, an `oa:TextPositionSelector`: `oa:start` and `oa:end` count
characters of that normalised text from 0, the end excluded).

The normalisation (normalise()): Unicode NFKC, then lowercase, then every character other than
the ASCII letters a-z and digits 0-9 removed (spaces, line breaks, punctuation, hyphens, accented
and non-Latin letters). The hash is the SHA-256 of the normalised quotation (ASCII bytes), in 64
lowercase hexadecimal digits. So "Sensor- based  Observations." and "sensorbased observations"
have the same hash; a change of a letter or a digit changes it.

With `--work`, the script reads every anchor of the work and slides a window of each anchor's
length over your normalised text: a window whose hash is the anchor's is the quotation, found
without knowing it (the observatory's position is tried first). Your text of the work (a PDF
converted with pdftotext, the publisher's HTML saved as text…) need not be the observatory's:
the normalisation removes the differences of layout, but not those of the text itself (a figure
or a footnote extracted in another place can split a passage). `--show` prints the normalised
window of your text that matched. Standard library only; the graph is read line by line, as the
observatory writes it (one triple per line).
"""
import argparse
import collections
import gzip
import hashlib
import io
import pathlib
import re
import sys
import unicodedata
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
GRAPHS = [ROOT / "explorer/build/public/data/kg.ttl.gz", ROOT / "explorer/data/kg.ttl.gz"]
RDF_TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type"
OA = "http://www.w3.org/ns/oa#"
SLR = "https://w3id.org/sosa-ssn-observatory/vocab#"
OWL_SAMEAS = "http://www.w3.org/2002/07/owl#sameAs"
PRISM_DOI = "http://prismstandard.org/namespaces/basic/2.0/doi"
WANTED = {OA + "hasSource", OA + "hasSelector", OA + "start", OA + "end", SLR + "quoteSha256", SLR + "quoteLength",
          SLR + "evidence", SLR + "about", SLR + "question", OWL_SAMEAS, PRISM_DOI}


def normalise(text):
    """The normalisation of the quotation anchors: NFKC, lowercase, only a-z and 0-9 kept."""
    return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKC", text).lower())


def sha256(normalised):
    return hashlib.sha256(normalised.encode("ascii")).hexdigest()


def fingerprint(quote):
    """(normalised quotation, its length, its SHA-256)."""
    n = normalise(quote)
    return n, len(n), sha256(n)


def read_graph(where):
    """The lines of the graph: a local file or a URL, gzip or not."""
    if re.match(r"https?://", where):
        req = urllib.request.Request(where, headers={"Accept": "text/turtle, application/n-triples;q=0.9, */*;q=0.1"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
    else:
        data = pathlib.Path(where).read_bytes()
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return io.StringIO(data.decode("utf-8"))


def literal(o):
    m = re.match(r'"((?:[^"\\]|\\.)*)"', o)
    return m.group(1).replace('\\"', '"').replace("\\\\", "\\") if m else None


class Anchors:
    """The anchors of a graph written one triple per line (the Turtle of scripts/build_kg.py,
    or N-Triples): {anchor: {source, sha, length, start, end, codings}}, and the works' DOIs and
    other IRIs (owl:sameAs)."""

    def __init__(self, lines):
        self.prefixes = {}
        self.anchor = collections.defaultdict(dict)
        self.bnode = collections.defaultdict(dict)
        self.selector = {}
        self.evidence = collections.defaultdict(list)
        self.coding = collections.defaultdict(dict)
        self.alias = {}
        for line in lines:
            line = line.strip()
            if line.startswith("@prefix"):
                m = re.match(r"@prefix\s+([\w-]*):\s*<([^>]*)>", line)
                if m:
                    self.prefixes[m.group(1)] = m.group(2)
                continue
            if not line or line.startswith("#") or not line.endswith("."):
                continue
            parts = line[:-1].rstrip().split(" ", 2)
            if len(parts) < 3:
                continue
            p = self.expand(parts[1])
            if p not in WANTED:
                continue
            self.triple(self.expand(parts[0]), p, parts[2].strip())
        for a, sel in self.selector.items():
            if sel in self.bnode:
                self.anchor[a].update(self.bnode[sel])

    def expand(self, t):
        if t == "a":
            return RDF_TYPE
        if t.startswith("<") and t.endswith(">"):
            return t[1:-1]
        if t.startswith("_:"):
            return t
        pfx, sep, local = t.partition(":")
        return self.prefixes.get(pfx, pfx + ":") + local if sep else t

    def triple(self, s, p, o):
        if p == SLR + "quoteSha256":
            self.anchor[s]["sha"] = literal(o)
        elif p == SLR + "quoteLength":
            self.anchor[s]["length"] = int(literal(o))
        elif p == OA + "hasSource":
            self.anchor[s]["source"] = self.expand(o)
        elif p == OA + "hasSelector":
            if o.startswith("["):   # [ a oa:TextPositionSelector ; oa:start "N"^^… ; oa:end "M"^^… ]
                for k in ("start", "end"):
                    m = re.search(rf'(?:oa:|<{re.escape(OA)}){k}>? "(\d+)"', o)
                    if m:
                        self.anchor[s][k] = int(m.group(1))
            else:
                self.selector[s] = self.expand(o)
        elif p in (OA + "start", OA + "end"):
            self.bnode[s][p[len(OA):]] = int(literal(o))
        elif p == SLR + "evidence":
            self.evidence[self.expand(o)].append(s)
        elif p in (SLR + "about", SLR + "question"):
            self.coding[s][p[len(SLR):]] = self.expand(o)
        elif p == OWL_SAMEAS:
            self.alias.setdefault(self.expand(o).lower(), s)
        elif p == PRISM_DOI:
            self.alias.setdefault("https://doi.org/" + (literal(o) or "").lower(), s)

    def of_work(self, work):
        """The anchors of a work given by its IRI in the graph, a DOI or an OpenAlex id."""
        w = work.strip()
        keys = [w, w.lower()]
        if re.fullmatch(r"10\.\S+", w):
            keys.append("https://doi.org/" + w.lower())
        if re.fullmatch(r"W\d+", w):
            keys.append("https://openalex.org/" + w.lower())
        iri = next((self.alias[k] for k in keys if k in self.alias), w)
        return iri, {a: x for a, x in self.anchor.items() if x.get("source") == iri}

    def by_hash(self, digest):
        return {a: x for a, x in self.anchor.items() if x.get("sha") == digest}

    def describe(self, a):
        x = self.anchor[a]
        where = f"at {x['start']:,}-{x['end']:,} of the observatory's normalised text" if "start" in x else \
            "not located in the observatory's text"
        qs = ", ".join(sorted(self.coding.get(c, {}).get("question", "?").rsplit("#", 1)[-1] for c in self.evidence.get(a, [])))
        return f"{a}\n    work {x.get('source')}; {x.get('length')} characters, {where}; quoted by the coding of {qs or '?'}"


def search(text, anchors):
    """{anchor: position in the normalised text} for the anchors found in it: each anchor's own
    position first, then every window of its length."""
    data = normalise(text).encode("ascii")
    found, todo = {}, collections.defaultdict(dict)
    for a, x in anchors.items():
        if not x.get("length") or not x.get("sha"):
            continue
        s = x.get("start")
        if s is not None and hashlib.sha256(data[s:s + x["length"]]).hexdigest() == x["sha"]:
            found[a] = s
        else:
            todo[x["length"]].setdefault(bytes.fromhex(x["sha"]), []).append(a)
    for n, want in todo.items():
        left = dict(want)
        for i in range(len(data) - n + 1):
            d = hashlib.sha256(data[i:i + n]).digest()
            if d in left:
                for a in left.pop(d):
                    found[a] = i
                if not left:
                    break
    return found, data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split("\n\n", 1)[1])
    ap.add_argument("quote", nargs="?", help="the quotation")
    ap.add_argument("--quote-file", help="a file that holds the quotation")
    ap.add_argument("--text", help="your text of the work (a text file, UTF-8)")
    ap.add_argument("--work", help="the work: its DOI, OpenAlex id (W…) or IRI in the graph")
    ap.add_argument("--graph", help="the graph (path or URL); default: " + " or ".join(str(p.relative_to(ROOT)) for p in GRAPHS))
    ap.add_argument("--show", action="store_true", help="print the normalised window of your text that matched")
    a = ap.parse_args(argv)
    quote = pathlib.Path(a.quote_file).read_text(encoding="utf-8") if a.quote_file else a.quote
    if quote is None and not (a.text and a.work):
        ap.error("give a quotation (or --quote-file), or --text and --work")
    text = pathlib.Path(a.text).read_text(encoding="utf-8", errors="replace") if a.text else None
    graph = a.graph or next((str(p) for p in GRAPHS if p.exists()), None)
    G = None
    if graph:
        G = Anchors(read_graph(graph))
        print(f"graph: {graph} ({len(G.anchor):,} anchors)")
    else:
        print("no graph found (--graph): the hash only")
    status = 0
    if quote is not None:
        n, length, digest = fingerprint(quote)
        print(f"quotation: {length} characters once normalised; SHA-256 {digest}")
        if a.show:
            print(f"normalised: {n}")
        if text is not None:
            pos = normalise(text).find(n) if n else -1
            print(f"your text: {'holds it at ' + format(pos, ',') + '-' + format(pos + length, ',') if pos >= 0 else 'does not hold it'} "
                  f"(normalised text of {len(normalise(text)):,} characters)")
        if G:
            hits = G.by_hash(digest)
            if a.work:
                iri, mine = G.of_work(a.work)
                hits = {k: v for k, v in hits.items() if k in mine}
            print(f"anchors with this hash: {len(hits)}")
            for k in sorted(hits):
                print("  " + G.describe(k))
            status = 0 if hits else 1
    elif G:
        iri, mine = G.of_work(a.work)
        print(f"work: {iri}: {len(mine)} anchors")
        found, data = search(text, mine)
        for k in sorted(mine, key=lambda k: (mine[k].get("start", 10**12), k)):
            x = mine[k]
            if k in found:
                same = " (the observatory's position)" if found[k] == x.get("start") else \
                    f" (the observatory: {x['start']:,})" if "start" in x else " (the observatory did not locate it)"
                print(f"  found at {found[k]:,}{same}: {k}")
                if a.show:
                    print(f"      {data[found[k]:found[k] + x['length']].decode('ascii')}")
            else:
                print(f"  not found ({x.get('length')} characters): {k}")
        print(f"{len(found)} of {len(mine)} anchors found in your text (normalised text of {len(data):,} characters)")
        status = 0 if found or not mine else 1
    return status


if __name__ == "__main__":
    sys.exit(main())
