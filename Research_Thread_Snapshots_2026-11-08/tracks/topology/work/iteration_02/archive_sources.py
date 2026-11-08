from pathlib import Path
from urllib.request import Request,urlopen
from html.parser import HTMLParser
from datetime import datetime,timezone
import hashlib,json,zipfile

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'work'/'iteration_02'; OUT=ROOT/'outputs'/'iteration_02'
(WORK/'sources').mkdir(exist_ok=True)
URLS={
 'thinning':'https://www.b-theory.com/manuscripts-html/binary-order-thinning/',
 'refinement':'https://www.b-theory.com/manuscripts-html/observation-refinement/',
 'acquisition':'https://www.b-theory.com/manuscripts-html/acquirable-predictive-models/',
 'signed_incidence':'https://arxiv.org/html/1303.3083',
 'rooted_forests':'https://arxiv.org/html/1512.07757v4',
 'gradients':'https://arxiv.org/html/2105.05388v2',
}
class Plain(HTMLParser):
 def __init__(self):super().__init__();self.skip=0;self.data=[]
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
  if t in ('p','div','section','li','h1','h2','h3','tr','br'):self.data.append('\n')
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
  if t in ('p','div','section','li','h1','h2','h3','tr'):self.data.append('\n')
 def handle_data(self,d):
  if not self.skip:self.data.append(d)

old={r['url']:r for r in json.loads((ROOT/'work'/'iteration_01'/'source_inventory.json').read_text())}
rows=[]
for name,url in URLS.items():
 row={'id':name,'url':url,'accessed_utc':datetime.now(timezone.utc).isoformat()}
 with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as response:data=response.read(3_000_001)
 assert len(data)<=3_000_000
 p=WORK/'sources'/(name+'.html');p.write_bytes(data)
 parser=Plain();parser.feed(data.decode('utf-8'))
 lines=[' '.join(s.split()) for s in ''.join(parser.data).splitlines()]
 p.with_suffix('.txt').write_text('\n'.join(s for s in lines if s),encoding='utf-8')
 row.update(sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),path=str(p),status='full_text_archived')
 if url in old:
  row['matches_iteration_01']=row['sha256']==old[url]['sha256'];assert row['matches_iteration_01']
 rows.append(row);print(name,len(data))
rows.append({'id':'zaslavsky_original','url':'https://davinci.fmph.uniba.sk/~matok1/diplomovka/sources/Zaslavsky-former.pdf',
 'access_date':'2026-11-04','status':'primary_1982_paper_inspected_via_web_text','sections':'8A-8B, signed incidence and rank',
 'doi':'https://doi.org/10.1016/0166-218X(82)90033-6',
 'correction_note':'Author lists errata to other sections; this report supplies its needed proofs directly.'})
rows.append({'id':'inherited_local_cumulative_paper','path':r'C:\Users\brian\Documents\Codex\2026-11-04\task-2\paper\02_cumulative.tex',
 'access':'read_only_in_iteration_01','role':'Existing structural-history (J,C) contract, not a new Bellman contribution.'})
(OUT/'sources.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
with zipfile.ZipFile(OUT/'source_snapshots.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 for p in sorted((WORK/'sources').iterdir()):z.write(p,'sources/'+p.name)
 z.write(OUT/'sources.json','sources.json')
