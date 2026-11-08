"""Bounded public-source snapshots. Never executes downloaded content."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import re
from html.parser import HTMLParser
import requests

ROOT = Path(__file__).resolve().parent
SOURCES = [
    ('btheory_r4', 'https://www.b-theory.com/manuscripts-html/reflective-self-models/'),
    ('btheory_acquisition', 'https://www.b-theory.com/manuscripts-html/acquirable-predictive-models/'),
    ('btheory_mind', 'https://www.b-theory.com/the-mind/'),
    ('btheory_p2', 'https://www.b-theory.com/manuscripts-html/binary-information-bounds/'),
    ('fleming_daw_2017', 'https://www.princeton.edu/~ndaw/fd17.pdf'),
    ('dekleer_williams_1989', 'https://ijcai.org/proceedings/1989/212'),
    ('nitinawarat_2013', 'https://vvv.ece.illinois.edu/papers/journal/niti-atia-veer-tac-2013.pdf'),
    ('gneiting_raftery_2007', 'https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf'),
    ('allman_2009', 'https://arxiv.org/abs/0809.5032'),
    ('chow_1970', 'https://research.ibm.com/publications/on-optimum-recognition-error-and-reject-tradeoff'),
    ('murphy_1973', 'https://journals.ametsoc.org/view/journals/apme/12/4/1520-0450_1973_012_0595_anvpot_2_0_co_2.xml'),
    ('hui_walter_1980', 'https://www.medicine.mcgill.ca/epidemiology/hanley/bios601/candh-ch0102/HuiWalter1980.pdf'),
]

class Extract(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.skip=0
    def handle_starttag(self, tag, attrs):
        if tag in ('script','style'): self.skip+=1
        if tag in ('p','div','h1','h2','h3','li','section','tr'): self.parts.append('\n')
    def handle_endtag(self, tag):
        if tag in ('script','style'): self.skip=max(0,self.skip-1)
    def handle_data(self, data):
        if not self.skip: self.parts.append(data)

def fetch(item):
    name,url=item
    rec={'id':name,'url':url,'access_date_client':'2026-11-04',
         'retrieved_utc':datetime.now(timezone.utc).isoformat()}
    try:
        response=requests.get(url,timeout=(10,25),headers={'User-Agent':'BTheoryResearch/1.0 source verification'},stream=True)
        rec.update(status_code=response.status_code,final_url=response.url)
        response.raise_for_status()
        data=bytearray()
        for block in response.iter_content(65536):
            data.extend(block)
            if len(data)>4_000_000: raise ValueError('4 MB source cap exceeded')
        is_pdf=data[:4]==b'%PDF'
        suffix='.pdf' if is_pdf else '.html'
        path=ROOT/'sources'/(name+suffix)
        if path.exists(): raise FileExistsError(path)
        path.write_bytes(data)
        rec.update(file=str(path.relative_to(ROOT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
        if is_pdf:
            from pypdf import PdfReader
            reader=PdfReader(path)
            content='\n\n'.join(page.extract_text() or '' for page in reader.pages)
            rec['pages']=len(reader.pages)
        else:
            parser=Extract(); parser.feed(bytes(data).decode('utf-8',errors='replace'))
            content=re.sub(r'\n\s*\n+','\n\n',''.join(parser.parts))
        (ROOT/'sources'/(name+'.txt')).write_text(content,encoding='utf-8')
        rec['text_chars']=len(content)
    except Exception as exc:
        rec['error']=str(exc)
    return rec

if __name__=='__main__':
    if (ROOT/'sources'/'retrieval_manifest.json').exists():
        raise SystemExit('Source collection already exists; preserve it. See retrieval_manifest.json.')
    with ThreadPoolExecutor(max_workers=3) as pool: results=list(pool.map(fetch,SOURCES))
    (ROOT/'sources'/'retrieval_manifest.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    for r in results: print(r['id'],r.get('status_code'),r.get('bytes'),r.get('error','OK'))
