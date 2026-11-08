"""Bounded public-primary-source retrieval; no authentication or external writes."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import urllib.request
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'sources'
OUT.mkdir(parents=True, exist_ok=True)
SOURCES = [
    ('r4.html', 'https://www.b-theory.com/manuscripts-html/reflective-self-models/'),
    ('acquisition.html', 'https://www.b-theory.com/manuscripts-html/acquirable-predictive-models/'),
    ('cm.html', 'https://www.b-theory.com/manuscripts-html/correspondence-matrices/'),
    ('lawvere.pdf', 'https://www.its.caltech.edu/~matilde/LawvereDiagonalArgCartesianClosedCats.pdf'),
    ('reflective_oracles.html', 'https://arxiv.org/html/1508.04145'),
    ('g_leakage.pdf', 'https://homepages.dcc.ufmg.br/~msalvim/publications/2012-CSF.pdf'),
    ('calibration.pdf', 'https://deanfoster.net/research/calibration.pdf'),
]

def fetch(item):
    name, url = item
    record = {'file': name, 'url': url, 'access_date_local': '2026-11-04',
              'attempt_utc': datetime.now(timezone.utc).isoformat()}
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'ResearchSourceCheck/1.0'})
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read(6_000_001)
            if len(data) > 6_000_000:
                raise ValueError('Source exceeds bounded 6 MB retrieval limit')
            record.update(final_url=response.url, content_type=response.headers.get('Content-Type'),
                          bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), status='ok')
        (OUT / name).write_bytes(data)
    except Exception as exc:
        record.update(status='failed', error=str(exc))
    return record

if __name__ == '__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(fetch, SOURCES))
    (ROOT / 'source_retrieval.json').write_text(json.dumps(records, indent=2), encoding='utf-8')
    print(json.dumps(records, indent=2))
