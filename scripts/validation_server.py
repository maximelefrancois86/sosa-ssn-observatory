#!/usr/bin/env python3
"""Serve the private, local human-validation workspace."""
import argparse
import json
import os
import secrets
import sys
import threading
from urllib.parse import urlsplit
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validation_store as store
from validation_pages import Pages, quotations
from human_validation import ROOT, work_links

ASSETS = Path(__file__).resolve().parent.parent / "validation-app"
CODEBOOK = Path(__file__).resolve().parent.parent / "protocol/patterns-codebook.md"
MAIN_CODEBOOK = Path(__file__).resolve().parent.parent / "protocol/codebook.toml"


def session_token():
    """The token the page sends with each save, kept in validation/.session-token (private, not
    versioned) so that a page left open keeps saving after the server restarts."""
    path = store.OUT / ".session-token"
    try:
        token = path.read_text(encoding="utf-8").strip()
        if len(token) >= 32:
            return token
    except OSError:
        pass
    token = secrets.token_urlsafe(32)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(token + "\n")
    return token


def citation(w):
    """Authors (year). Title. Venue."""
    authors = [a.split()[-1] for a in (w.get("authors") or []) if a and a.split()]
    who = ", ".join(authors[:3]) + (" et al." if len(authors) > 3 else "")
    parts = [f"{who} ({w.get('year') or 'n.d.'})." if who else f"({w.get('year') or 'n.d.'}).",
             (w.get("title") or "").rstrip(".") + ".", w.get("venue") or ""]
    return " ".join(x for x in parts if x and x != ".").strip()


TOKEN = session_token()
LOCK = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def valid_host(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

    def respond(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; connect-src 'self'; style-src 'self'; "
                         "script-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def json_response(self, status, data):
        self.respond(status, json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def do_GET(self):
        if not self.valid_host():
            return self.json_response(403, {"error": "Invalid host"})
        assets = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                  "/style.css": ("style.css", "text/css")}
        if self.path in assets:
            name, content_type = assets[self.path]
            self.respond(200, (ASSETS / name).read_bytes(), content_type + "; charset=utf-8")
        elif self.path == "/codebook":
            # the codebook of the modelling choices, as the agents read it (Markdown, plain text)
            self.respond(200, CODEBOOK.read_bytes(), "text/plain; charset=utf-8")
        elif self.path == "/api/codebook":
            # its sections by number ("P1" ...), shown beside each question of the blind coding
            sections, current = {}, None
            for line in CODEBOOK.read_text(encoding="utf-8").splitlines():
                if line.startswith("## "):
                    current = line[3:].split(".", 1)[0].strip()
                    sections[current] = [line[3:]]
                elif current:
                    sections[current].append(line)
            self.json_response(200, {k: "\n".join(v).strip() for k, v in sections.items()})
        elif self.path == "/api/main-codebook":
            # the codebook of the works (engagement, version, errors...), for the Codebook tab
            import tomllib
            book = tomllib.loads(MAIN_CODEBOOK.read_text(encoding="utf-8"))
            qs = {q["id"]: q for q in book.get("question", [])}
            out = []
            for q in book.get("question", []):
                meaning = q.get("meaning") or qs.get(q.get("meaning_from"), {}).get("meaning") or {}
                values = q.get("values") or (q.get("fields") or {}).get("code") or []
                out.append({"id": q["id"], "label": q.get("label", q["id"]),
                            "values": [[v, meaning.get(v, "")] for v in values] or
                                      [[k, v] for k, v in meaning.items()]})
            self.json_response(200, out)
        elif self.path == "/api/data":
            with LOCK:
                state = store.load()
                rows = {name: store.overlay(name, values, state) for name, values in self.server.rows.items()}
            self.json_response(200, {"token": TOKEN, "revision": state["revision"], "rows": rows,
                                     "fields": {name: list(spec[3]) for name, spec in store.SHEETS.items()},
                                     "locked_workbooks": self.server.locked})
        elif urlsplit(self.path).path.startswith("/pdf/"):
            pdf = self.server.pages.pdfs.get(urlsplit(self.path).path.removeprefix("/pdf/"))
            if pdf is None:
                return self.json_response(404, {"error": "PDF not found"})
            try:
                self.respond(200, pdf.read_bytes(), "application/pdf")
            except OSError as exc:
                self.json_response(500, {"error": f"Could not read the PDF: {exc}"})
        else:
            self.json_response(404, {"error": "Not found"})

    def do_POST(self):
        if not self.valid_host():
            return self.json_response(403, {"error": "Invalid host"})
        if self.path != "/api/save":
            return self.json_response(404, {"error": "Not found"})
        if self.headers.get("Origin") != f"http://127.0.0.1:{self.server.server_port}":
            return self.json_response(403, {"error": "Invalid origin"})
        if self.headers.get("X-Validation-Token") != TOKEN:
            return self.json_response(403, {"error": "Invalid session token"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 65536:
                raise ValueError("Invalid request size")
            data = json.loads(self.rfile.read(length))
            name, identity, values = data["table"], data["key"], data["values"]
            if name not in store.SHEETS or identity not in self.server.identities[name]:
                raise ValueError("Unknown validation item")
            with LOCK:
                state = store.load()
                if data["revision"] != state["revision"]:
                    return self.json_response(409, {"error": "Decisions changed in another tab. Reload before editing."})
                previous = state["decisions"][name].get(identity, {})
                if not isinstance(values, dict):
                    raise ValueError("Invalid decision")
                updated = {**previous, **values}
                updated = {field: value for field, value in updated.items() if value != ""}
                if updated:
                    state["decisions"][name][identity] = updated
                else:
                    state["decisions"][name].pop(identity, None)
                state["revision"] += 1
                store.save(state)
            self.json_response(200, {"revision": state["revision"]})
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            self.json_response(400, {"error": str(exc)})
        except OSError as exc:
            self.json_response(500, {"error": f"Could not save decisions: {exc}"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    rows = store.workbook_rows()
    works = {work["id"]: work for work in
             json.loads((ROOT / "explorer/data/works.json").read_text(encoding="utf-8"))["works"]}
    # the full reference in place of the title, so that the year shows at a glance
    for name in store.SHEETS:
        for row in rows[name]:
            if row.get("Item") in works:
                row["Title"] = citation(works[row["Item"]]) or row.get("Title")
    for row in rows["blind"]:
        row["Work"] = work_links(works.get(row["Item"], {"id": row["Item"]}))[0]
    pages = Pages()
    for row in rows["name_works"]:
        row["_pages"] = pages.find(row["Item"], [row["Written name"]])
    for row in rows["facts"]:
        row["_pages"] = pages.find(row["Item"], quotations(row.get("Quotations")))
    for row in rows["disagreements"]:
        row["_pages"] = pages.find(row["Item"], quotations(row.get("First quotations")) +
                                   quotations(row.get("Second quotations")))
    for row in rows["patterns_adjudicate"]:
        row["_pages"] = pages.find(row["Item"], quotations(row.get("First quotations")) +
                                   quotations(row.get("Second quotations")))
    for name in store.SHEETS:
        for row in rows[name]:
            if row.get("Item"):
                row["_pdf"] = pages.pdf(row["Item"])
    if not store.PATH.exists():
        store.save(store.import_workbooks(rows))
        print(f"Imported existing workbook decisions into {store.PATH}", flush=True)
    state = store.load()
    for name in store.SHEETS:
        store.overlay(name, rows[name], state)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    server.rows = rows
    server.pages = pages
    server.identities = {name: {store.key(row, spec[2]) for row in rows[name]}
                         for name, spec in store.SHEETS.items()}
    server.locked = [filename for filename in ("names.xlsx", "facts.xlsx")
                     if (store.OUT / f".~lock.{filename}#").exists()]
    print(f"Validation app: http://127.0.0.1:{server.server_port}/", flush=True)
    if server.locked:
        print("Open workbooks: only changes saved before startup were imported: " + ", ".join(server.locked), flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
