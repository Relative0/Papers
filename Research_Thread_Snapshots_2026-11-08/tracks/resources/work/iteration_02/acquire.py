from pathlib import Path
from urllib.request import urlopen, Request
from html.parser import HTMLParser
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import hashlib, json
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[2]
DEST=Path(__file__).resolve().parent/'sources'
DEST.mkdir(parents=True,exist_ok=True)
URLS={
'wiedemer2023':'https://arxiv.org/html/2307.05596v1',
'schug2024':'https://proceedings.iclr.cc/paper_files/paper/2024/file/6b40b312ce4933f4f2d1ac0b0b6b07f7-Paper-Conference.pdf',
'rojas2018':'https://www.jmlr.org/papers/volume19/16-432/16-432.pdf',
'parascandolo2018':'https://proceedings.mlr.press/v80/parascandolo18a.html',
'berg2020':'https://arxiv.org/html/2005.07445v1',
'btheory-hierarchy':'https://www.b-theory.com/manuscripts-html/hierarchical-concepts/',
'btheory-factorization':'https://www.b-theory.com/structured-boolean-factorization/',
}
class Extract(HTMLParser):
    def __init__(self): super().__init__(); self.text=[]; self.skip=0
    def handle_starttag(self,t,a):
        if t in ('script','style'): self.skip+=1
        if t in ('p','div','h1','h2','h3','li','tr','section'): self.text.append('\n')
    def handle_endtag(self,t):
        if t in ('script','style'): self.skip-=1
    def handle_data(self,s):
        if not self.skip:self.text.append(s)
def get(item):
    name,url=item
    row={'name':name,'url':url,'access_date':'2026-11-04','accessed_utc':datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=35) as r:
            raw=r.read(12000000);row.update(status=r.status,final_url=r.url,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        ext='.pdf' if url.endswith('.pdf') else '.html'
        path=DEST/(name+ext);path.write_bytes(raw)
        if ext=='.pdf':
            pdf=PdfReader(path);row['pages']=len(pdf.pages)
            text='\n'.join(f'\nPAGE {i+1}\n'+(p.extract_text() or '') for i,p in enumerate(pdf.pages))
        else:
            e=Extract();e.feed(raw.decode('utf-8',errors='replace'));text='\n'.join(' '.join(z.split()) for z in ''.join(e.text).splitlines() if z.strip())
        (DEST/(name+'.txt')).write_text(text,encoding='utf-8')
    except Exception as e:row['error']=repr(e)
    return row

preserved=list((ROOT/'outputs/iteration_01').glob('*'))
preserved += [ROOT.parent/'task-4/source/b-theory-self-awareness-review.html',ROOT.parent/'task-4/source/bundle/source-inventory.json',ROOT.parent/'task-2/paper/01_foundations.tex',ROOT.parent/'task-2/paper/04_experiments.tex']
baseline=[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in preserved if p.is_file()]
(DEST.parent/'preserved-inputs-before.json').write_text(json.dumps(baseline,indent=2)+'\n',encoding='utf-8')
with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(get,URLS.items()))
(DEST/'acquisition-ledger.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows,indent=2))
