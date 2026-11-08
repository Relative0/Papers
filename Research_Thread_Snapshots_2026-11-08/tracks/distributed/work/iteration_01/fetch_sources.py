"""Bounded public-source capture. No credentials, external writes, or packages."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import Request, urlopen
from pypdf import PdfReader

BASE = Path(__file__).resolve().parent
DEST = BASE / "sources"
DEST.mkdir(exist_ok=True)
SOURCES = [
    ("mind", "https://www.b-theory.com/manuscripts/mind-five-finite-constructions-r1-2026-10-05.pdf", "MIND, first research edition, 5 October 2026; section 5 M4 read closely"),
    ("lamport1978", "https://lamport.azurewebsites.net/pubs/time-clocks.pdf", "Lamport 1978, Time, Clocks, and the Ordering of Events; partial order and clock conditions"),
    ("chandy_lamport1985", "https://lamport.azurewebsites.net/pubs/chandy.pdf", "Chandy and Lamport 1985, Distributed Snapshots; process and channel state distinction"),
    ("kask_bte", "https://ics.uci.edu/~dechter/publications/r92.pdf", "Kask, Dechter, Larrosa, Cozman; Bucket-Tree Elimination, sections 3-4"),
    ("yokoo1998", "https://jmvidal.cse.sc.edu/library/yokoo98a.pdf", "Yokoo et al. 1998, Distributed CSP, sections 2 and 6; independent AI reviewer inspection"),
    ("bfmy1983", "https://s3.us.cloud-object-storage.appdomain.cloud/res-files/500-jacm83a.pdf", "Beeri, Fagin, Maier, Yannakakis 1983, Theorem 3.4; independent AI reviewer inspection"),
    ("harary1958", "https://msp.org/pjm/1958/8-4/pjm-v8-n4-p11-p.pdf", "Harary 1958, On the number of bi-colored graphs, section 6 restatement of balance theorem"),
    ("robinson2016", "https://arxiv.org/html/1603.01446", "Robinson, Sheaves are the canonical data structure for sensor integration, version 3; section 5.2 before Example 30"),
    ("abramsky_brandenburger2011", "https://arxiv.org/html/1102.0264v7", "Abramsky and Brandenburger 2011, sections 2, 3 and 6; CSP versus probabilistic contextuality"),
    ("abramsky2013", "https://arxiv.org/html/1208.6416", "Abramsky, Relational Databases and Bell's Theorem, sections 2.3 and 6.1"),
]

def fetch(item):
    key, url, note = item
    rec = dict(id=key, requested_url=url, access_date_local="2026-11-04", reading_scope=note)
    try:
        with urlopen(Request(url, headers={"User-Agent": "BTheory-Research/1.0"}), timeout=25) as response:
            data = response.read(10_000_001)
            if len(data) > 10_000_000:
                raise ValueError("source exceeds 10 MB bound")
            rec.update(final_url=response.url, content_type=response.headers.get("Content-Type"), retrieved_utc=datetime.now(timezone.utc).isoformat())
        suffix = ".pdf" if data.startswith(b"%PDF") else ".html"
        path = DEST / (key + suffix)
        path.write_bytes(data)
        rec.update(status="captured", file=str(path), bytes=len(data), sha256=sha256(data).hexdigest())
        if suffix == ".pdf":
            reader = PdfReader(path)
            text_path = path.with_suffix(".txt")
            text_path.write_text("\n".join(f"PAGE {i+1}\n{page.extract_text()}" for i, page in enumerate(reader.pages)), encoding="utf-8")
            rec.update(pages=len(reader.pages), extracted_text=str(text_path))
    except Exception as exc:
        rec.update(status="capture_failed", error=str(exc))
    return rec

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(fetch, SOURCES))
    (BASE / "source-capture.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
    print(json.dumps([{k:v for k,v in r.items() if k in {"id","status","bytes","error"}} for r in records], indent=2))
