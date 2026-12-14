#!/usr/bin/env python3
"""The time to load the knowledge graph of the SOSA/SSN Usage Observatory in a browser.

    ~/.venvs/grr/bin/python -I scripts/browser_load_time.py [--root explorer/build/public] [--runs 5]

Serves the public build with its own server (explorer/deploy/serve.py, on 127.0.0.1) and, in
headless Chromium (Playwright), opens the site in a fresh browser context for each run and
times what the application does before its first query: the module worker kg-worker.js
initialises Oxigraph (WebAssembly), downloads data/kg.ttl.gz, decompresses it and parses it into
a store. `seconds` is the median of the runs from the message "load" to the answer "ready";
`parse_seconds` the median time of the parse alone (as the worker measures it). The server is
local: the download takes no network time, so the figure is a lower bound for a remote user;
the machine is the author's (its CPU is recorded).

Writes results/kg-browser-load.json (with the triples of the graph, from meta.json, so that
scripts/competency_questions.py takes it only for the same graph). Playwright and Chromium:
the venv ~/.venvs/grr (`make -C explorer load-time`).
"""
import argparse
import datetime as _dt
import json
import pathlib
import platform
import statistics
import subprocess
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "results/kg-browser-load.json"

JS = """async () => {
  const w = new Worker("kg-worker.js", { type: "module" });
  const t0 = performance.now();
  const r = await new Promise((ok, ko) => {
    w.onmessage = (e) => { if (e.data.type === "ready") ok(e.data); else if (e.data.type === "error") ko(new Error(e.data.message)); };
    w.onerror = (e) => ko(new Error(e.message || "worker error"));
    w.postMessage({ type: "load", url: "data/kg.ttl.gz", id: 1 });
  });
  const total = performance.now() - t0;
  w.terminate();
  return { total, parse: r.ms, triples: r.triples };
}"""


def cpu():
    try:
        for line in open("/proc/cpuinfo", encoding="utf-8"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default=str(ROOT / "explorer/build/public"))
    ap.add_argument("--port", type=int, default=8796)
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    root = pathlib.Path(a.root).resolve()
    meta = json.loads((root / "data/meta.json").read_text(encoding="utf-8"))
    srv = subprocess.Popen([sys.executable, "-I", str(ROOT / "explorer/deploy/serve.py"), "--root", str(root),
                            "--host", "127.0.0.1", "--port", str(a.port)], stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{a.port}/"
    try:
        for _ in range(100):
            try:
                if urllib.request.urlopen(url + "healthz", timeout=1).status == 200:
                    break
            except OSError:
                time.sleep(0.1)
        runs = []
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for _ in range(a.runs):
                ctx = browser.new_context()
                page = ctx.new_page()
                page.goto(url + "#/", wait_until="load")
                runs.append(page.evaluate(JS))
                ctx.close()
            version = browser.version
            browser.close()
    finally:
        srv.terminate()
        srv.wait()
    secs = statistics.median(r["total"] for r in runs) / 1000
    parse = statistics.median(r["parse"] for r in runs) / 1000
    out = {"generated_by": "slr/scripts/browser_load_time.py", "date": _dt.date.today().isoformat(),
           "data_date": meta.get("date"), "triples": runs[0]["triples"],
           "graph_bytes": (root / "data/kg.ttl.gz").stat().st_size,
           "seconds": round(secs, 2), "parse_seconds": round(parse, 2),
           "runs": [{"seconds": round(r["total"] / 1000, 2), "parse_seconds": round(r["parse"] / 1000, 2)} for r in runs],
           "browser": f"Chromium {version} (headless, Playwright)", "cpu": cpu(),
           "server": "explorer/deploy/serve.py on 127.0.0.1 (no network time)"}
    pathlib.Path(a.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"{pathlib.Path(a.out).name}: {secs:.2f} s (median of {len(runs)}; parse {parse:.2f} s), "
          f"{out['triples']:,} triples, {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
