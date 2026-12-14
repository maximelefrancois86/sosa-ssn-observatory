"""Find exact evidence on the pages of the PDF that supplied the extracted text."""
import json
import re
from functools import lru_cache

from fulltext_sources import giving_runs
from human_validation import ROOT


def normalize(text):
    return re.sub(r"\s+", " ", re.sub(r"-\n(?=[a-z])", "", text)).strip()


class Pages:
    def __init__(self):
        self.runs = giving_runs()
        self.works = {w["id"]: w for w in
                      json.loads((ROOT / "explorer/data/works.json").read_text(encoding="utf-8"))["works"]}
        with (ROOT / "screening/items.jsonl").open(encoding="utf-8") as file:
            self.items = {item["item"]: item for item in map(json.loads, file)}
        self.pdfs = {}

    @lru_cache(maxsize=256)
    def source(self, item):
        work = self.works.get(item, {})
        text_item = work.get("text_item") or item
        record = self.items.get(text_item)
        if not record or record["source"] != "oa-pdf" or not text_item.startswith("openalex:"):
            return None
        oa_id = text_item.split(":", 1)[1]
        run = self.runs.get(oa_id)
        if not run:
            return None
        folder = ROOT / "fulltext/oa-pdf" / run[0]["stamp"]
        pdf, text = folder / f"{oa_id}.pdf", folder / f"{oa_id}.txt"
        if not pdf.is_file() or not text.is_file():
            return None
        self.pdfs[oa_id] = pdf
        return oa_id, [normalize(page) for page in text.read_text(encoding="utf-8", errors="replace").split("\f")]

    def pdf(self, item):
        """The local PDF that supplied the text, whole, or None (text from another source)."""
        source = self.source(item)
        if source:
            return {"url": f"/pdf/{source[0]}"}
        record = self.items.get(self.works.get(item, {}).get("text_item") or item)
        return {"source": record["source"]} if record else None

    def find(self, item, snippets):
        source = self.source(item)
        if not source:
            return []
        oa_id, pages = source
        needles = [normalize(snippet) for snippet in snippets if snippet and len(normalize(snippet)) >= 3]
        return [{"page": index, "url": f"/pdf/{oa_id}#page={index}"}
                for index, page in enumerate(pages, 1)
                if any(needle in page for needle in needles)]


def quotations(value):
    return re.findall(r"“([^”]+)”", value or "")
