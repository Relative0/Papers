"""Retrieve task-relevant public HTML, save read-only evidence and hashes."""
from pathlib import Path
from urllib.request import Request, urlopen
from html.parser import HTMLParser
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parent / "sources"
URLS = {
    "btheory-r4": "https://www.b-theory.com/manuscripts-html/reflective-self-models/",
    "btheory-acquisition": "https://www.b-theory.com/manuscripts-html/acquirable-predictive-models/",
    "btheory-hierarchy": "https://www.b-theory.com/manuscripts-html/hierarchical-concepts/",
    "btheory-factorization": "https://www.b-theory.com/structured-boolean-factorization/",
    "berg-hypothesis-2020": "https://arxiv.org/html/2005.07445v1",
    "berg-estimation-2021": "https://proceedings.mlr.press/v134/berg21a.html",
    "information-bottleneck": "https://arxiv.org/abs/physics/0004057",
    "cover-finite-sample": "https://statistics.stanford.edu/technical-reports/optimal-finite-memory-learning-algorithms-finite-sample-problem",
    "causal-representations": "https://arxiv.org/abs/2102.11107",
}


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1
        if tag in ("p", "div", "h1", "h2", "h3", "li", "br", "tr", "section"):
            self.parts.append("\n")
    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden -= 1
    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    ledger = []
    for name, url in URLS.items():
        row = {"name": name, "requested_url": url,
               "accessed_utc": datetime.now(timezone.utc).isoformat(),
               "access_date_user_timezone": "2026-11-04"}
        try:
            req = Request(url, headers={"User-Agent": "Mozilla/5.0 (research source verification)"})
            with urlopen(req, timeout=25) as r:
                raw = r.read(3_000_000)
                row.update(status=r.status, final_url=r.url, bytes=len(raw),
                           sha256=hashlib.sha256(raw).hexdigest())
            ROOT.joinpath(name+".html").write_bytes(raw)
            parser = Text()
            parser.feed(raw.decode("utf-8", errors="replace"))
            txt = "\n".join(" ".join(line.split()) for line in "".join(parser.parts).splitlines() if line.strip())
            ROOT.joinpath(name+".txt").write_text(txt, encoding="utf-8")
            row["text_chars"] = len(txt)
        except Exception as e:
            row["error"] = repr(e)
        ledger.append(row)
        print(json.dumps(row))
    ROOT.joinpath("acquisition-ledger.json").write_text(json.dumps(ledger, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
