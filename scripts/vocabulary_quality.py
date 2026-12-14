#!/usr/bin/env python3
"""The quality of the observatory's vocabulary, by FOOPS! and OOPS!.

    python3 -I scripts/vocabulary_quality.py submit --label after \\
        --ttl explorer/build/public/vocab.ttl --rdf explorer/build/public/vocab.rdf [--uri URL]
    python3 -I scripts/vocabulary_quality.py report --before STAMP --after STAMP

`submit` sends the public vocabulary (Maxime, 2026-11-15: the public vocabulary may be sent
to these two services) to
- FOOPS! (https://w3id.org/foops), the FAIR validator of ontologies: the Turtle file
  (POST https://foops.linkeddata.es/assessOntologyFile) and, with --uri, its address
  (POST .../assessOntology), which adds the checks that need the ontology to be resolved
  (persistent IRI, content negotiation, HTML documentation, registries);
- OOPS! (https://oops.linkeddata.es), the pitfall scanner, its REST service (POST
  https://oops.linkeddata.es/rest, the RDF/XML in an OOPSRequest).
It writes, in raw/, under one stamp (local time): the files sent (`STAMP-vocab-LABEL.ttl`,
`.rdf`), the responses as received (`STAMP-foops-LABEL-file.json`, `-uri.json`,
`STAMP-oops-LABEL.xml`), and a manifest (`STAMP-vocabulary-quality-LABEL-manifest.json`: the
services, the HTTP status, sizes and SHA-256 of what was sent and received). Raw files are
never rewritten.

`report` reads the raw files of two stamps (before and after the fixes of build_kg.py and
linked_data.py) and writes results/vocabulary-quality.json (`macro_prefix` "vq": the FOOPS!
score and checks, file and address, and the OOPS! pitfalls by importance, `-before` and
`-after`) and results/vocabulary-quality.md (every check and pitfall, and what is not fixed,
with why). The responses are downloaded data: parsed as JSON and XML only. Standard library.
"""
import argparse
import datetime as _dt
import hashlib
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request
import uuid
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
OUT_JSON = ROOT / "results/vocabulary-quality.json"
OUT_MD = ROOT / "results/vocabulary-quality.md"
FOOPS_FILE = "https://foops.linkeddata.es/assessOntologyFile"
FOOPS_URI = "https://foops.linkeddata.es/assessOntology"
OOPS = "https://oops.linkeddata.es/rest"
OOPS_NS = "{http://www.oeg-upm.net/oops}"
AGENT = "sosa-ssn-observatory-vocabulary-check/1.0"
IMPORTANCE = ["Critical", "Important", "Minor"]

# Why a check or pitfall is not fixed (FOOPS! check abbreviation, OOPS! pitfall code)
NOT_FIXED = {
    "URI1": "the ontology IRI, https://w3id.org/sosa-ssn-observatory/vocab, does not resolve until the w3id "
            "pull request (perma-id/w3id.org#7186) is merged; the server already answers it at the address "
            "it will redirect to",
    "URI2": "submitted by its address on the site, whereas its IRI is the w3id one: passes once w3id redirects",
    "VER2": "the version IRI .../vocab/1.1 resolves through w3id only (the site redirects it to /vocab)",
    "DOC1": "the HTML documentation exists (vocab.html, by content negotiation on /vocab); FOOPS! asks the "
            "w3id IRI for it, which does not resolve yet",
    "CN1": "content negotiation is served by the site (Turtle, RDF/XML, JSON-LD, N-Triples, HTML); FOOPS! "
           "tries the w3id IRI, which does not resolve yet",
    "FIND2": "the prefix slr is not registered in prefix.cc or LOV: registering it is a public action, "
             "for Maxime to decide",
    "FIND3": "the vocabulary is in no public registry (LOV…): a public action, for Maxime to decide",
    "FIND_3_BIS": "as FIND3: metadata in a registry need the vocabulary registered",
    "OM3": "publisher and logo: the vocabulary has no logo, and who publishes it (an institution?) is "
           "Maxime's to decide; the DOI given is that of the observatory's Zenodo record, which holds the "
           "code that defines the vocabulary",
    "OM5_2": "publisher: as OM3",
    "P04": "foaf:Person and foaf:Organization are declared (P34) for the creators and their organisations, "
           "and no term of the vocabulary refers to them: minor",
    "P08": "the classes of other vocabularies are declared with a label and a comment; OOPS! may still want "
           "annotations the vocabulary cannot give them (they are not its terms): minor",
    "P13": "no inverse properties, by choice: the graph does not materialise inverses, and declaring "
           "inverses no triple uses would make the documentation promise links the data lack; SPARQL "
           "reads each property both ways: minor",
}


def stamp():
    return _dt.datetime.now().strftime("%Y-%m-%dT%H%M")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def post(url, body, ctype, accept, tries=3):
    """(status, bytes) of a POST, retried on a 5xx answer or a network error."""
    last = None
    for i in range(tries):
        req = urllib.request.Request(url, data=body, method="POST",
                                     headers={"Content-Type": ctype, "Accept": accept, "User-Agent": AGENT})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            last = (e.code, e.read())
            if e.code < 500:
                return last
        except (urllib.error.URLError, TimeoutError) as e:
            last = (0, str(e).encode())
        time.sleep(10 * (i + 1))
    return last


def multipart(field, name, data, ctype):
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{field}\"; filename=\"{name}\"\r\n"
            f"Content-Type: {ctype}\r\n\r\n").encode() + data + f"\r\n--{boundary}--\r\n".encode()
    return body, f"multipart/form-data; boundary={boundary}"


def submit(a):
    st = stamp()
    ttl, rdf = pathlib.Path(a.ttl).read_bytes(), pathlib.Path(a.rdf).read_bytes()
    if b"]]>" in rdf:
        raise SystemExit("the RDF/XML holds ']]>': it cannot go in the CDATA of an OOPS! request")
    files, calls = {}, []
    for ext, data in (("ttl", ttl), ("rdf", rdf)):
        p = RAW / f"{st}-vocab-{a.label}.{ext}"
        p.write_bytes(data)
        files[ext] = p
    body, ctype = multipart("file", "vocab.ttl", ttl, "text/turtle")
    status, got = post(FOOPS_FILE, body, ctype, "application/json")
    out = RAW / f"{st}-foops-{a.label}-file.json"
    out.write_bytes(got)
    calls.append({"service": "FOOPS!", "endpoint": FOOPS_FILE, "sent": files["ttl"].name, "sent_sha256": sha(ttl),
                  "status": status, "received": out.name, "received_bytes": len(got), "received_sha256": sha(got)})
    if a.uri:
        payload = json.dumps({"ontologyUri": a.uri}).encode()
        status, got = post(FOOPS_URI, payload, "application/json", "application/json")
        out = RAW / f"{st}-foops-{a.label}-uri.json"
        out.write_bytes(got)
        calls.append({"service": "FOOPS!", "endpoint": FOOPS_URI, "sent": {"ontologyUri": a.uri}, "status": status,
                      "received": out.name, "received_bytes": len(got), "received_sha256": sha(got)})
    req = ('<?xml version="1.0" encoding="UTF-8"?>\n<OOPSRequest>\n<OntologyURI></OntologyURI>\n<OntologyContent><![CDATA['
           + rdf.decode("utf-8") + ']]></OntologyContent>\n<Pitfalls></Pitfalls>\n<OutputFormat>XML</OutputFormat>\n'
           '</OOPSRequest>\n').encode("utf-8")
    status, got = post(OOPS, req, "application/xml", "application/xml")
    out = RAW / f"{st}-oops-{a.label}.xml"
    out.write_bytes(got)
    calls.append({"service": "OOPS!", "endpoint": OOPS, "sent": files["rdf"].name, "sent_sha256": sha(rdf),
                  "request": "OOPSRequest, the RDF/XML in OntologyContent, all pitfalls, OutputFormat XML",
                  "status": status, "received": out.name, "received_bytes": len(got), "received_sha256": sha(got)})
    man = {"stamp": st, "label": a.label, "generated_by": "scripts/vocabulary_quality.py submit",
           "authorised": "Maxime, 2026-11-15: the public vocabulary may be sent to FOOPS! and OOPS!", "calls": calls}
    (RAW / f"{st}-vocabulary-quality-{a.label}-manifest.json").write_text(json.dumps(man, indent=1) + "\n", encoding="utf-8")
    for c in calls:
        print(f"{c['service']} {c['endpoint']}: HTTP {c['status']}, {c['received']} ({c['received_bytes']:,} bytes)")
    print(f"stamp {st}")
    return 0 if all(c["status"] == 200 for c in calls) else 1


def foops(path):
    """{score, checks: [{id, title, principle, category, status, passed, run, explanation}]} or None."""
    if not path.exists():
        return None
    d = json.loads(path.read_text(encoding="utf-8"))
    checks = [{"id": c.get("abbreviation"), "title": c.get("title"), "principle": c.get("principle_id"),
               "category": c.get("category_id"), "status": c.get("status"), "passed": c.get("total_passed_tests"),
               "run": c.get("total_tests_run"), "explanation": " ".join(str(c.get("explanation", "")).split())}
              for c in d.get("checks", [])]
    return {"file": path.name, "score": d.get("overall_score"), "checks": checks,
            "passed": sum(c["status"] == "ok" for c in checks), "n": len(checks)}


def oops(path):
    """{pitfalls: [{code, name, importance, affected: [...]}], by importance} or None. The service
    puts the number of affected elements of a pitfall inside it, or right after it."""
    if not path.exists():
        return None
    root = ET.fromstring(path.read_bytes())
    pits = []
    for p in root.findall(f"{OOPS_NS}Pitfall"):
        pits.append({"code": p.findtext(f"{OOPS_NS}Code"), "name": p.findtext(f"{OOPS_NS}Name"),
                     "importance": p.findtext(f"{OOPS_NS}Importance"),
                     "affected": sorted({e.text for e in p.iter(f"{OOPS_NS}AffectedElement") if e.text})})
    return {"file": path.name, "pitfalls": pits,
            "by_importance": {k: sum(p["importance"] == k for p in pits) for k in IMPORTANCE}}


def report(a):
    runs = {}
    for label, st in (("before", a.before), ("after", a.after)) + ((("deployed", a.deployed),) if a.deployed else ()):
        runs[label] = {"stamp": st,
                       "foops_file": foops(RAW / f"{st}-foops-{label}-file.json"),
                       "foops_uri": foops(RAW / f"{st}-foops-{label}-uri.json"),
                       "oops": oops(RAW / f"{st}-oops-{label}.xml")}
        if not runs[label]["foops_file"] or not runs[label]["oops"]:
            raise SystemExit(f"raw/{st}-*-{label}*: FOOPS! (file) or OOPS! response missing")
    macros = {}
    for label, r in runs.items():
        for mode in ("file", "uri"):
            f = r[f"foops_{mode}"]
            if f:
                tag = "" if mode == "file" else "-uri"
                macros[f"foops{tag}-score-{label}"] = f"{f['score']:.2f}"
                macros[f"foops{tag}-checks-passed-{label}"] = str(f["passed"])
                macros[f"foops{tag}-checks-{label}"] = str(f["n"])
                macros[f"foops{tag}-failed-{label}"] = ", ".join(c["id"].replace("_", "\\_")
                                                             for c in f["checks"] if c["status"] != "ok")
        d = _dt.datetime.strptime(r["stamp"][:10], "%Y-%m-%d")
        macros[f"date-{label}"] = f"{d.day} {d.strftime('%B %Y')}"
        for k, n in r["oops"]["by_importance"].items():
            macros[f"oops-{k.lower()}-{label}"] = str(n)
    out = {"generated_by": "slr/scripts/vocabulary_quality.py", "date": _dt.date.today().isoformat(),
           "macro_prefix": "vq", "macros": macros, "runs": runs, "not_fixed": NOT_FIXED}
    OUT_JSON.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    L = ["# Quality of the vocabulary: FOOPS! and OOPS!", "",
         f"Generated by `scripts/vocabulary_quality.py report` on {out['date']} from the raw responses of "
         f"`raw/{a.before}-*-before*` (the vocabulary 1.0 as published) and `raw/{a.after}-*-after*` (the "
         "vocabulary of `make -C explorer public`, after the fixes). FOOPS! scores the FAIR principles "
         "(https://w3id.org/foops); OOPS! lists modelling pitfalls (https://oops.linkeddata.es). "
         "FOOPS! assesses a file without the checks that need to resolve the ontology, and an address with them.", ""]
    L += ["## Summary", "", "| | before | after |", "|---|---|---|"]
    for mode, name in (("file", "FOOPS! score, Turtle file"), ("uri", "FOOPS! score, by address")):
        cells = []
        for label in ("before", "after"):
            f = runs[label][f"foops_{mode}"]
            cells.append(f"{f['score']:.2f} ({f['passed']} of {f['n']} checks passed)" if f else "not run")
        L.append(f"| {name} | " + " | ".join(cells) + " |")
    for k in IMPORTANCE:
        L.append(f"| OOPS! pitfalls, {k.lower()} | " + " | ".join(str(runs[x]["oops"]["by_importance"][k])
                                                               for x in ("before", "after")) + " |")
    L.append("")
    for label in ("before", "after"):
        r = runs[label]
        for mode in ("file", "uri"):
            f = r[f"foops_{mode}"]
            if not f:
                continue
            L += [f"## FOOPS! {label}, {'Turtle file' if mode == 'file' else 'by address'} (`raw/{f['file']}`)", "",
                  "| check | principle | status | tests | explanation |", "|---|---|---|---|---|"]
            for c in f["checks"]:
                L.append(f"| {c['id']}: {c['title']} | {c['principle']} | {c['status']} | {c['passed']}/{c['run']} | "
                         f"{c['explanation'].replace('|', '/')} |")
            L.append("")
        L += [f"## OOPS! {label} (`raw/{r['oops']['file']}`)", "", "| pitfall | importance | elements |", "|---|---|---|"]
        for p in r["oops"]["pitfalls"]:
            L.append(f"| {p['code']} {p['name']} | {p['importance']} | {len(p['affected'])}: "
                     + ", ".join(f"`{x}`" for x in p["affected"]) + " |")
        L.append("")
    after = runs["after"]
    left = [c["id"] for m in ("foops_file", "foops_uri") if after[m] for c in after[m]["checks"] if c["status"] != "ok"]
    left += [p["code"] for p in after["oops"]["pitfalls"]]
    if not after["foops_uri"] and runs["before"]["foops_uri"]:   # the checks only an address runs
        in_file = {c["id"] for c in after["foops_file"]["checks"]}
        left += [c["id"] for c in runs["before"]["foops_uri"]["checks"] if c["status"] != "ok" and c["id"] not in in_file]
    L += ["## Not fixed", "", "What the last runs still report, and why. The fixed vocabulary is not deployed yet: "
          "the checks that only an assessment by address runs are those of the first run.", ""]
    for k in dict.fromkeys(left):
        L.append(f"- **{k}**: {NOT_FIXED.get(k, 'to examine')}.")
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{OUT_JSON.relative_to(ROOT)}, {OUT_MD.relative_to(ROOT)}: " + ", ".join(f"{k} {v}" for k, v in macros.items()))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("submit")
    s.add_argument("--label", required=True)
    s.add_argument("--ttl", required=True)
    s.add_argument("--rdf", required=True)
    s.add_argument("--uri")
    r = sub.add_parser("report")
    r.add_argument("--before", required=True)
    r.add_argument("--after", required=True)
    r.add_argument("--deployed", help="a later run on the deployed vocabulary, by file and by its address")
    a = ap.parse_args(argv)
    return submit(a) if a.cmd == "submit" else report(a)


if __name__ == "__main__":
    sys.exit(main())
