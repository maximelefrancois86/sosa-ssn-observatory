#!/usr/bin/env python3
"""The server of the SOSA/SSN Usage Observatory, inside its container.

    python3 -I serve.py --root /site --host 0.0.0.0 --port 8000

Serves the files of the public build (`make public`: the application and its data) read only,
with the media types the application needs (WebAssembly, JavaScript modules, a gzip graph
served as such), `/healthz` for the container's health check, and no directory listing.
Apache forwards https://ci.mines-stetienne.fr/sosa-ssn-observatory/ to it
(deploy/sosa-ssn-observatory.conf), and https://w3id.org/sosa-ssn-observatory/<path> redirects
there with its path (and the request's Accept header), so that the IRIs of the graph and of its
vocabulary are dereferenced here, with content negotiation (Accept, q-values; HTML when the
client says nothing or accepts anything; 406 when nothing offered is acceptable; Vary: Accept):

- `/vocab` (the ontology <https://w3id.org/sosa-ssn-observatory/vocab>, and so every term of
  the hash namespace vocab#): HTML, the pyLODE page vocab.html; text/turtle, application/rdf+xml,
  application/ld+json, application/n-triples, the files vocab.ttl, .rdf, .jsonld, .nt (also
  served as such). `/vocab/<version>`, the version IRI, redirects to `/vocab` while it is the
  current version (meta.json `vocab_version`), and is 404 otherwise.
- `/kg/<kind>/<key>`, a resource of the graph (base IRI: meta.json `base`): HTML, a 303 to its
  page in the explorer (a work, the work a coding, pattern or citation is about, the other
  record's work, a person's or a venue's works, a seed or a coder in the glossary, a version's
  works) or to the explorer's home; RDF (the four types above, or `/kg/<kind>/<key>.ttl`,
  `.nt`, `.jsonld`, `.rdf`), its description: every triple whose subject it is, with the
  blank nodes they reach, and the triples `<coding> slr:about <it>` that point to it (a work
  thus leads to its codings). 404 for an IRI that has no triple; `/kg/` leads to `kg/dataset`.

The descriptions come from data/kg.nt (scripts/linked_data.py: N-Triples, sorted, so that the
triples of a subject follow one another), indexed by subject at start-up (an offset and a length
per subject: about 30,000 subjects, a few MB) and read from the file at each request. Standard
library only: the container runs it with `python3 -I`.
"""
import argparse
import http.server
import json
import pathlib
import re
import sys
import urllib.parse

# the pages may only send requests (fetch, XMLHttpRequest, WebSocket, beacons) to this site:
# the SPARQL engine is vendored (vendor/oxigraph/), and neither Sparklis nor YASGUI can query
# another endpoint, even from an edited address (Maxime, 2026-11-14)
CSP = "connect-src 'self'; form-action 'self'; base-uri 'self'; frame-ancestors 'self'"
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".mjs": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".json": "application/json", ".wasm": "application/wasm", ".gz": "application/gzip",
         ".ttl": "text/turtle; charset=utf-8", ".nt": "application/n-triples; charset=utf-8",
         ".rdf": "application/rdf+xml; charset=utf-8", ".jsonld": "application/ld+json; charset=utf-8",
         ".rq": "application/sparql-query; charset=utf-8",
         ".svg": "image/svg+xml", ".png": "image/png",
         ".ico": "image/x-icon", ".md": "text/markdown; charset=utf-8", ".txt": "text/plain; charset=utf-8",
         ".map": "application/json", ".woff2": "font/woff2", ".woff": "font/woff"}

# the representations, in the server's order of preference (ties of q go to the first)
MEDIA = {"html": "text/html", "turtle": "text/turtle", "jsonld": "application/ld+json",
         "rdfxml": "application/rdf+xml", "ntriples": "application/n-triples"}
ALIASES = {"application/xhtml+xml": "html", "application/x-turtle": "turtle"}
EXT = {"html": "html", "ttl": "turtle", "jsonld": "jsonld", "rdf": "rdfxml", "nt": "ntriples"}
FILE_EXT = {"html": "html", "turtle": "ttl", "jsonld": "jsonld", "rdfxml": "rdf", "ntriples": "nt"}
RDF_TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type"
XSD_STRING = "http://www.w3.org/2001/XMLSchema#string"


def negotiate(accept, offered):
    """The key (of MEDIA) of the best representation among `offered` for an Accept header
    (RFC 9110, 12.5.1): each type gets the q of the most specific range that matches it (type,
    type/*, */*), the highest q wins, ties go to the order of `offered`. No header: the first.
    None: nothing offered is acceptable."""
    if not accept or not accept.strip():
        return offered[0]
    ranges = []
    for part in accept.split(","):
        bits = [b.strip() for b in part.split(";")]
        mt = bits[0].lower()
        if "/" not in mt:
            continue
        q = 1.0
        for b in bits[1:]:
            k, _, v = b.partition("=")
            if k.strip().lower() == "q":
                try:
                    q = min(max(float(v), 0.0), 1.0)
                except ValueError:
                    q = 0.0
        ranges.append((mt, q))
    best, best_q = None, 0.0
    for key in offered:
        q_key = 0.0
        for t in [MEDIA[key]] + [a for a, k in ALIASES.items() if k == key]:
            spec, q_t = -1, 0.0
            for mt, q in ranges:
                s = 3 if mt == t else 2 if mt == t.split("/")[0] + "/*" else 1 if mt == "*/*" else -1
                if s > spec or (s == spec and q > q_t):
                    spec, q_t = s, q
            q_key = max(q_key, q_t if spec > 0 else 0.0)
        if q_key > best_q:
            best, best_q = key, q_key
    return best


# ---------- N-Triples, and the other syntaxes of a description ----------
LINE = re.compile(r'^(<[^>]*>|_:\S+) <([^>]*)> (.*) \.$')
LITERAL = re.compile(r'^"((?:[^"\\]|\\.)*)"(?:\^\^<([^>]*)>|@([A-Za-z0-9-]+))?$')
ESC = {"t": "\t", "b": "\b", "n": "\n", "r": "\r", "f": "\f", '"': '"', "'": "'", "\\": "\\"}
LOCAL = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*$")
XML_BAD = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]")


def unescape(s):
    return re.sub(r'\\(u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8}|.)',
                  lambda m: chr(int(m.group(1)[1:], 16)) if m.group(1)[0] in "uU" and len(m.group(1)) > 1
                  else ESC.get(m.group(1), m.group(1)), s)


def parse(line):
    """(subject, predicate, object) of an N-Triples line; a term is ('iri', v), ('bnode', label) or
    ('literal', value, datatype or None, language or None)."""
    m = LINE.match(line)
    if not m:
        return None
    s, p, o = m.groups()
    subj = ("bnode", s[2:]) if s.startswith("_:") else ("iri", s[1:-1])
    if o.startswith("<"):
        obj = ("iri", o[1:-1])
    elif o.startswith("_:"):
        obj = ("bnode", o[2:])
    else:
        lm = LITERAL.match(o)
        if not lm:
            return None
        obj = ("literal", unescape(lm.group(1)), lm.group(2), lm.group(3))
    return subj, p, obj


class Turtle:
    def __init__(self, prefixes):
        self.prefixes = sorted(prefixes.items(), key=lambda kv: -len(kv[1]))
        self.used = set()

    def iri(self, u):
        for p, ns in self.prefixes:
            if u.startswith(ns) and LOCAL.match(u[len(ns):]):
                self.used.add(p)
                return f"{p}:{u[len(ns):]}"
        return f"<{u}>"

    def term(self, t, raw):
        if t[0] == "iri":
            return self.iri(t[1])
        if t[0] == "bnode":
            return "_:" + t[1]
        # the N-Triples literal is valid Turtle; only its datatype is shortened
        m = re.match(r'^(".*")\^\^<([^>]*)>$', raw)
        return f"{m.group(1)}^^{self.iri(m.group(2))}" if m else raw

    def write(self, lines):
        blocks, cur, body = [], None, []
        for line in lines:
            t = parse(line)
            if not t:
                continue
            s, p, o = t
            raw_o = LINE.match(line).group(3)
            if s != cur:
                if cur:
                    blocks.append(body)
                cur, body = s, [self.term(s, None)]
            pred = "a" if p == RDF_TYPE else self.iri(p)
            body.append((pred, self.term(o, raw_o)))
        if cur:
            blocks.append(body)
        out = []
        for b in blocks:
            head, pos = b[0], b[1:]
            pos.sort(key=lambda po: po[0] != "a")
            out.append(head + " " + " ;\n    ".join(f"{p} {o}" for p, o in pos) + " .")
        pre = "".join(f"@prefix {p}: <{ns}> .\n" for p, ns in sorted(self.prefixes) if p in self.used)
        return pre + "\n" + "\n\n".join(out) + "\n"


def jsonld(lines):
    """Expanded JSON-LD: one node object per subject."""
    nodes = {}
    for line in lines:
        t = parse(line)
        if not t:
            continue
        s, p, o = t
        sid = s[1] if s[0] == "iri" else "_:" + s[1]
        n = nodes.setdefault(sid, {"@id": sid})
        if p == RDF_TYPE and o[0] != "literal":
            n.setdefault("@type", []).append(o[1] if o[0] == "iri" else "_:" + o[1])
            continue
        if o[0] == "iri":
            v = {"@id": o[1]}
        elif o[0] == "bnode":
            v = {"@id": "_:" + o[1]}
        else:
            v = {"@value": o[1]}
            if o[3]:
                v["@language"] = o[3]
            elif o[2] and o[2] != XSD_STRING:
                v["@type"] = o[2]
        n.setdefault(p, []).append(v)
    return json.dumps(list(nodes.values()), ensure_ascii=False, indent=1) + "\n"


def rdfxml(lines, prefixes):
    """RDF/XML: one rdf:Description per subject (None if a predicate has no XML name)."""
    def x(s, attr=False):
        s = XML_BAD.sub("", s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return s.replace('"', "&quot;") if attr else s
    ns_of, extra = {}, {}
    known = sorted(prefixes.items(), key=lambda kv: -len(kv[1]))

    def qname(u):
        for p, ns in known:
            if u.startswith(ns) and re.match(r"^[A-Za-z_][A-Za-z0-9_.-]*$", u[len(ns):]):
                ns_of[p] = ns
                return f"{p}:{u[len(ns):]}"
        m = re.match(r"^(.*[/#])([A-Za-z_][A-Za-z0-9_.-]*)$", u)
        if not m:
            return None
        p = extra.setdefault(m.group(1), f"ns{len(extra)}")
        ns_of[p] = m.group(1)
        return f"{p}:{m.group(2)}"
    descs, cur, body = [], None, []
    for line in lines:
        t = parse(line)
        if not t:
            continue
        s, p, o = t
        if s != cur:
            if cur:
                descs.append((cur, body))
            cur, body = s, []
        q = qname(p)
        if q is None:
            return None
        if o[0] == "iri":
            body.append(f'    <{q} rdf:resource="{x(o[1], True)}"/>')
        elif o[0] == "bnode":
            body.append(f'    <{q} rdf:nodeID="{x(o[1], True)}"/>')
        else:
            a = f' xml:lang="{x(o[3], True)}"' if o[3] else f' rdf:datatype="{x(o[2], True)}"' if o[2] and o[2] != XSD_STRING else ""
            body.append(f"    <{q}{a}>{x(o[1])}</{q}>")
    if cur:
        descs.append((cur, body))
    ns_of["rdf"] = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           "<rdf:RDF " + "\n         ".join(f'xmlns:{p}="{x(ns, True)}"' for p, ns in sorted(ns_of.items())) + ">"]
    for s, body in descs:
        about = f'rdf:about="{x(s[1], True)}"' if s[0] == "iri" else f'rdf:nodeID="{x(s[1], True)}"'
        out += [f"  <rdf:Description {about}>", *body, "  </rdf:Description>"]
    out.append("</rdf:RDF>")
    return "\n".join(out) + "\n"


class Graph:
    """data/kg.nt, indexed by subject: {subject term as written: (offset, length)}."""

    ABOUT = b"<https://w3id.org/sosa-ssn-observatory/vocab#about>"

    def __init__(self, path):
        self.path, self.index, self.about, self.stamp = path, {}, {}, None
        self.load()

    def load(self):
        """(Re)index the file; called again when it changes (a new release copied in place while
        the container runs: offsets of an older file would serve other subjects' triples)."""
        path = self.path
        self.index, self.about = {}, {}
        if not path.exists():
            self.stamp = None
            sys.stderr.write(f"{path}: absent, the resources of kg/ are not served\n")
            return
        st = path.stat()
        self.stamp = (st.st_mtime_ns, st.st_size)
        off, cur, start = 0, None, 0
        with open(path, "rb") as f:
            for line in f:
                s = line.split(b" ", 1)[0]
                if s != cur:
                    if cur is not None:
                        self.index[cur] = (start, off - start)
                    cur, start = s, off
                parts = line.split(b" ", 2)
                if len(parts) == 3 and parts[1] == self.ABOUT:
                    o = parts[2].rsplit(b" .", 1)[0].strip()
                    self.about.setdefault(o, []).append((off, len(line)))
                off += len(line)
            if cur is not None:
                self.index[cur] = (start, off - start)
        sys.stderr.write(f"{path}: {len(self.index):,} subjects\n")

    def lines(self, subject):
        """The lines whose subject is `subject` (a term as written), then those of the blank nodes
        they reach."""
        try:
            st = self.path.stat()
            if (st.st_mtime_ns, st.st_size) != self.stamp:
                self.load()
        except FileNotFoundError:
            return []
        out, todo, seen = [], [subject], set()
        with open(self.path, "rb") as f:
            while todo:
                s = todo.pop(0)
                if s in seen or s.encode() not in self.index:
                    continue
                seen.add(s)
                off, n = self.index[s.encode()]
                f.seek(off)
                for line in f.read(n).decode("utf-8").splitlines():
                    out.append(line)
                    o = line.rsplit(" ", 2)[-2] if line.endswith(" .") else ""
                    if o.startswith("_:"):
                        todo.append(o)
            # the codings about this resource (incoming slr:about)
            for off, n in self.about.get(subject.encode(), []):
                f.seek(off)
                out.append(f.read(n).decode("utf-8").rstrip("\n"))
        return out


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, **TYPES}
    site = None   # set by main(): meta.json, the graph

    def do_GET(self):
        self.route(head=False)

    def do_HEAD(self):
        self.route(head=True)

    def route(self, head):
        path = urllib.parse.urlsplit(self.path).path
        if path == "/healthz":
            return self.reply(200, b"ok\n", "text/plain", head=head)
        if path == "/vocab" or path.startswith("/vocab/"):
            return self.vocab(path, head)
        if path in ("/kg", "/kg/"):
            return self.redirect(303, "dataset" if path == "/kg/" else "kg/dataset", head, vary=False)
        if path.startswith("/kg/"):
            return self.resource(path, head)
        return super().do_HEAD() if head else super().do_GET()

    # ----- responses -----
    def reply(self, code, body, ctype, head=False, headers=()):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        if not head:
            self.wfile.write(body)

    def redirect(self, code, location, head, vary=True):
        body = f"See {location}\n".encode()
        self.reply(code, body, "text/plain; charset=utf-8", head,
                   [("Location", location)] + ([("Vary", "Accept")] if vary else []))

    def not_acceptable(self, offered, head):
        body = ("Not acceptable. Available: " + ", ".join(MEDIA[k] for k in offered) + "\n").encode()
        self.reply(406, body, "text/plain; charset=utf-8", head, [("Vary", "Accept")])

    def not_found(self, head, vary=True):
        self.reply(404, b"Not found\n", "text/plain; charset=utf-8", head, [("Vary", "Accept")] if vary else [])

    # ----- the vocabulary -----
    def vocab(self, path, head):
        meta = self.site["meta"]
        if path.startswith("/vocab/"):
            v = path[len("/vocab/"):]
            if v and v == meta.get("vocab_version"):
                return self.redirect(302, "../vocab", head, vary=False)
            return self.not_found(head, vary=False)
        offered = [k for k in MEDIA if (self.site["root"] / f"vocab.{FILE_EXT[k]}").is_file()]
        if not offered:
            return self.not_found(head, vary=False)
        key = negotiate(self.headers.get("Accept"), offered)
        if key is None:
            return self.not_acceptable(offered, head)
        name = f"vocab.{FILE_EXT[key]}"
        body = (self.site["root"] / name).read_bytes()
        links = ", ".join(f'<vocab.{FILE_EXT[k]}>; rel="alternate"; type="{MEDIA[k]}"' for k in offered)
        hdrs = [("Vary", "Accept"), ("Content-Location", name), ("Link", links)]
        if key != "html":
            hdrs.append(("Access-Control-Allow-Origin", "*"))
        self.reply(200, body, TYPES["." + FILE_EXT[key]], head, hdrs)

    # ----- the resources of the graph -----
    def resource(self, path, head):
        meta, graph = self.site["meta"], self.site["graph"]
        rest = path[len("/kg/"):]
        key = None
        m = re.match(r"^(.*)\.([a-z]+)$", rest)
        if m and m.group(2) in EXT and EXT[m.group(2)] != "html":
            rest, key = m.group(1), EXT[m.group(2)]
        iri = meta["base"] + rest
        lines = graph.lines(f"<{iri}>") if rest else []
        if not lines:
            return self.not_found(head)
        offered = list(MEDIA)
        if key is None:
            key = negotiate(self.headers.get("Accept"), offered)
            if key is None:
                return self.not_acceptable(offered, head)
            if key == "html":
                up = "../" * (path.count("/") - 1) or "./"
                return self.redirect(303, up + self.page(iri, lines), head)
        if key == "turtle":
            body = Turtle(meta["prefixes"]).write(lines)
        elif key == "jsonld":
            body = jsonld(lines)
        elif key == "rdfxml":
            body = rdfxml(lines, meta["prefixes"])
            if body is None:
                return self.not_acceptable(["turtle", "jsonld", "ntriples"], head)
        else:
            body = "\n".join(lines) + "\n"
        local = rest.rsplit("/", 1)[-1]
        hdrs = [("Vary", "Accept"), ("Access-Control-Allow-Origin", "*"),
                ("Content-Location", f"{local}.{FILE_EXT[key]}"),
                ("Link", f'<{local}>; rel="describes"')]
        self.reply(200, body.encode("utf-8"), TYPES["." + FILE_EXT[key]], head, hdrs)

    def page(self, iri, lines, depth=0):
        """The address, relative to the site, of the explorer's page of a resource of the graph
        (scripts/build_kg.py, explorer/app.js: its routes)."""
        meta = self.site["meta"]
        slr, base = meta["vocab"] + "#", meta["base"]
        props = {}
        for line in lines:
            t = parse(line)
            if t and t[0] == ("iri", iri):
                props.setdefault(t[1], []).append(t[2])

        def first(p):
            v = props.get(p)
            return v[0] if v else None
        q = urllib.parse.quote
        kind, _, key = iri[len(base):].partition("/")
        if kind == "work":
            if first(slr + "stratum"):
                return "#/work/" + q("s2orc:" + key[3:] if key.startswith("s2-") else "openalex:" + key, safe="")
            of = first("http://purl.org/dc/terms/isVersionOf")
            if of and of[0] == "iri" and depth == 0:
                return self.page(of[1], self.site["graph"].lines(f"<{of[1]}>"), 1)
            seed = first(slr + "seedKey")
            if seed:
                return "#/methodology?g=" + q("seeds:" + seed[1], safe="")
        for p in (slr + "about", "http://purl.org/spar/cito/hasCitingEntity"):
            o = first(p)
            if o and o[0] == "iri" and depth == 0:
                return self.page(o[1], self.site["graph"].lines(f"<{o[1]}>"), 1)
        if kind in ("person", "publisher", "venue"):
            name = first("http://xmlns.com/foaf/0.1/name") or first("http://purl.org/dc/terms/title")
            if name:
                return "#/works?q=" + q(name[1], safe="")
        if kind == "agent":
            return "#/methodology?g=" + q("coding:" + key, safe="")
        if kind == "artefact":
            return "#/works?version_used=" + q(key, safe="") if key in ("ssn-xg", "sosa-ssn-2017", "ssn-2023") else "#/terms"
        return "#/"

    def list_directory(self, path):  # no listing
        self.send_error(404)
        return None

    def end_headers(self):
        # data change with each release; the browser asks again (304 when unchanged)
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", CSP)
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default="/site")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args(argv)
    root = pathlib.Path(a.root).resolve()
    meta = json.loads((root / "data/meta.json").read_text(encoding="utf-8"))
    Handler.site = {"root": root, "meta": meta, "graph": Graph(root / "data/kg.nt")}

    def handler(*args, **kw):
        return Handler(*args, directory=str(root), **kw)
    http.server.ThreadingHTTPServer((a.host, a.port), handler).serve_forever()


if __name__ == "__main__":
    sys.exit(main())
