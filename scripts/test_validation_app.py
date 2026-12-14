import copy
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validation_store as store
from validation_pages import normalize, quotations
import validation_server


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.rows = {name: [] for name in store.SHEETS}
        self.rows["names"] = [{"Class": "case", "Written name": "sosa:sensor",
                               "Your verdict": "error", "Comment": "checked"}]

    def test_import_persist_and_overlay(self):
        state = store.import_workbooks(self.rows)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "decisions.json"
            store.save(state, path)
            actual = store.load(path)
            self.assertEqual(actual, state)
            row = store.overlay("names", self.rows["names"], actual)[0]
            self.assertEqual(row["Your verdict"], "error")
            self.assertEqual(row["Comment"], "checked")
            identity = store.key(row, store.SHEETS["names"][2])
            actual["decisions"]["names"][identity] = {"Comment": "new"}
            self.assertEqual(store.overlay("names", self.rows["names"], actual)[0]["Your verdict"], "")

    def test_several_values_and_new_table(self):
        spec = ("several", ["simple-literal", "qudt"])
        self.assertTrue(store.allowed(spec, "simple-literal, qudt"))
        self.assertFalse(store.allowed(spec, "qudt, qudt"))
        self.assertFalse(store.allowed(spec, "unknown"))
        state = store.import_workbooks(self.rows)
        del state["decisions"]["patterns_blind"]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "decisions.json"
            path.write_text(json.dumps(state), encoding="utf-8")
            self.assertEqual(store.load(path)["decisions"]["patterns_blind"], {})

    def test_missing_and_invalid_decisions_fail(self):
        state = store.import_workbooks(self.rows)
        with self.assertRaisesRegex(ValueError, "do not exist"):
            store.overlay("names", [], state)
        bad = copy.deepcopy(state)
        next(iter(bad["decisions"]["names"].values()))["Your verdict"] = "invented"
        with self.assertRaises(ValueError):
            store.validate(bad)

    def test_pdf_matching_normalization(self):
        self.assertEqual(normalize("multi-\nline   text"), "multiline text")
        self.assertEqual(quotations("“first”\n“second”"), ["first", "second"])

    def test_http_save_restart_and_conflict(self):
        state = store.import_workbooks(self.rows)
        with tempfile.TemporaryDirectory() as directory:
            original = store.PATH
            store.PATH = Path(directory) / "decisions.json"
            try:
                store.save(state)
                server = ThreadingHTTPServer(("127.0.0.1", 0), validation_server.Handler)
                server.rows = self.rows
                server.identities = {name: {store.key(row, spec[2]) for row in self.rows[name]}
                                     for name, spec in store.SHEETS.items()}
                server.locked = []
                thread = threading.Thread(target=server.serve_forever)
                thread.start()
                try:
                    base = f"http://127.0.0.1:{server.server_port}"
                    with urllib.request.urlopen(base + "/api/data") as response:
                        data = json.load(response)
                    identity = store.key(self.rows["names"][0], store.SHEETS["names"][2])
                    payload = {"table": "names", "key": identity, "values": {"Comment": "edited"},
                               "revision": data["revision"]}

                    def send(body, origin=base):
                        request = urllib.request.Request(base + "/api/save", data=json.dumps(body).encode(),
                            headers={"Content-Type": "application/json", "Origin": origin,
                                     "X-Validation-Token": data["token"]})
                        return urllib.request.urlopen(request)

                    with send(payload) as response:
                        self.assertEqual(json.load(response)["revision"], 1)
                    self.assertEqual(store.load()["decisions"]["names"][identity]["Comment"], "edited")
                    with self.assertRaises(urllib.error.HTTPError) as conflict:
                        send(payload)
                    self.assertEqual(conflict.exception.code, 409)
                    with self.assertRaises(urllib.error.HTTPError) as forbidden:
                        send(payload, "http://example.org")
                    self.assertEqual(forbidden.exception.code, 403)
                finally:
                    server.shutdown()
                    thread.join()
                    server.server_close()
            finally:
                store.PATH = original


if __name__ == "__main__":
    unittest.main()
