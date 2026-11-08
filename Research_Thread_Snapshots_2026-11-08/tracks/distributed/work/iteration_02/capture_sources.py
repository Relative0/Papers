from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import json
from urllib.request import urlopen,Request
from pypdf import PdfReader

base=Path(__file__).resolve().parent
sources=[
 ('temporal_csp1991','https://ftp.cs.ucla.edu/pub/stat_ser/r113-L-reprint.pdf','Dechter, Meiri, Pearl (1991), Temporal Constraint Networks, sections 2-3'),
 ('dpop2005','https://www.eecis.udel.edu/~decker/courses/886f06/pubs/DPOP.pdf','Petcu and Faltings (2005), A Scalable Method for Multiagent Constraint Optimization, sections 4-5 and 7'),
 ('cairo_rizzi2017','https://drops.dagstuhl.de/storage/00lipics/lipics-vol090-time2017/LIPIcs.TIME.2017.8/LIPIcs.TIME.2017.8.pdf','Cairo and Rizzi (2017), Dynamic Controllability Made Simple, section 2'),
 ('tree_clustering1989','https://cse.unl.edu/~choueiry/Documents/TreeClusteringDechter1989.pdf','Dechter and Pearl (1989), Tree Clustering for Constraint Networks; primary retrieval attempted'),
]
def fetch(source):
 key,url,scope=source
 rec=dict(id=key,url=url,access_date='2026-11-04',scope=scope)
 try:
  with urlopen(Request(url,headers={'User-Agent':'BTheory-Research/1.0'}),timeout=25) as r:
   data=r.read(10_000_001)
   assert len(data)<=10_000_000 and data.startswith(b'%PDF')
   rec.update(final_url=r.url,retrieved_utc=datetime.now(timezone.utc).isoformat())
  p=base/'sources'/(key+'.pdf');p.write_bytes(data)
  reader=PdfReader(p)
  p.with_suffix('.txt').write_text('\n'.join('PAGE '+str(i+1)+'\n'+page.extract_text() for i,page in enumerate(reader.pages)),encoding='utf-8')
  rec.update(status='captured',file=str(p),sha256=sha256(data).hexdigest(),bytes=len(data),pages=len(reader.pages))
 except Exception as e: rec.update(status='capture_failed',error=str(e))
 return rec
with ThreadPoolExecutor(max_workers=4) as pool: result=list(pool.map(fetch,sources))
(base/'source-capture.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
