from pathlib import Path
import urllib.request, hashlib, json, concurrent.futures
from datetime import datetime, timezone

ROOT=Path(__file__).parent
DEST=ROOT/'sources'
DEST.mkdir(exist_ok=True)
SOURCES=[
 ('decision_regions.pdf','https://proceedings.mlr.press/v33/javdani14.pdf'),
 ('controlled_sensing.html','https://arxiv.org/html/1205.0858'),
 ('markov_control_cost.html','https://arxiv.org/html/1310.1844'),
 ('change_diagnosis.html','https://arxiv.org/html/0710.4847'),
 ('r4.html','https://www.b-theory.com/manuscripts-html/reflective-self-models/'),
]
def fetch(pair):
 name,url=pair
 result={'file':name,'url':url,'access_date':'2026-11-04','timezone':'Asia/Bangkok','utc':datetime.now(timezone.utc).isoformat()}
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ResearchSourceCheck/1.0'}),timeout=25) as r:
   data=r.read(5_000_001)
   if len(data)>5_000_000: raise ValueError('5 MB source size bound exceeded')
   result.update(status='ok',final_url=r.url,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
  (DEST/name).write_bytes(data)
 except Exception as e: result.update(status='failed',error=str(e))
 return result
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: result=list(pool.map(fetch,SOURCES))
(ROOT/'retrievals.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
