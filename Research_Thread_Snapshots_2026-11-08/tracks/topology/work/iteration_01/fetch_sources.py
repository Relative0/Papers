"""Archive only the public primary sources used in this iteration."""
from pathlib import Path
from urllib.request import Request, urlopen
from html.parser import HTMLParser
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parent
SOURCES = {
    "prolt": "https://www.b-theory.com/manuscripts-html/logical-topology/",
    "thinning": "https://www.b-theory.com/manuscripts-html/binary-order-thinning/",
    "refinement": "https://www.b-theory.com/manuscripts-html/observation-refinement/",
    "acquisition": "https://www.b-theory.com/manuscripts-html/acquirable-predictive-models/",
    "zigzag": "https://arxiv.org/html/0812.0197v1",
    "ec2": "https://arxiv.org/html/1010.3091v2",
    "blackwell_primary": "https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-24/issue-2/Equivalent-Comparisons-of-Experiments/10.1214/aoms/1177729032.full",
    "blackwell_proof": "https://websites.umich.edu/tborgers/BlackwellDominance.pdf",
}

class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        if tag in ("p", "div", "section", "h1", "h2", "h3", "li", "tr", "br"):
            self.parts.append("\n")
    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
        if tag in ("p", "div", "section", "h1", "h2", "h3", "li", "tr"):
            self.parts.append("\n")
    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)

def main():
    inventory = []
    for name, url in SOURCES.items():
        row = {"id": name, "url": url, "accessed_utc": datetime.now(timezone.utc).isoformat()}
        try:
            req = Request(url, headers={"User-Agent": "Mozilla/5.0 (public research archive)"})
            with urlopen(req, timeout=25) as response:
                data = response.read(3_000_001)
                if len(data) > 3_000_000:
                    raise ValueError("source exceeds 3 MB bound")
                row["final_url"] = response.url
                row["content_type"] = response.headers.get_content_type()
            suffix = ".pdf" if data.startswith(b"%PDF") else ".html"
            path = ROOT / "sources" / (name + suffix)
            path.write_bytes(data)
            row.update(file=str(path.relative_to(ROOT)), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
            if suffix == ".html":
                parser = Text()
                parser.feed(data.decode("utf-8", errors="replace"))
                lines = [" ".join(line.split()) for line in "".join(parser.parts).splitlines()]
                (ROOT / "sources" / (name + ".txt")).write_text("\n".join(line for line in lines if line), encoding="utf-8")
            print(name, row["bytes"], row["content_type"])
        except Exception as exc:
            row["error"] = type(exc).__name__ + ": " + str(exc)
            print(name, row["error"])
        inventory.append(row)
    (ROOT / "source_inventory.json").write_text(json.dumps(inventory, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
