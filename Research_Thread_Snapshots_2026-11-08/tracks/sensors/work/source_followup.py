from pathlib import Path
import sys,json,hashlib,re
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'outputs'/'iteration_01'))
from collect_sources import fetch

class Links(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            for k,v in attrs:
                if k=='href': self.links.append(v)

p=Links(); p.feed((ROOT/'outputs'/'iteration_01'/'sources'/'btheory_p2.html').read_text(encoding='utf-8'))
print('P2 manuscript file links:',*[x for x in p.links if '.pdf' in x or '.txt' in x],sep='\n')
rows=[fetch(('hui_walter_1980_abstract','https://pubmed.ncbi.nlm.nih.gov/7370371/')),
      fetch(('maniscalco_lau_2012','https://brianmaniscalco.org/wp-content/uploads/2018/10/Maniscalco-Lau-2012-Consc-Cog-corrected.pdf'))]
manifest=ROOT/'outputs'/'iteration_01'/'sources'/'retrieval_manifest.json'
data=json.loads(manifest.read_text(encoding='utf-8')); data+=rows
manifest.write_text(json.dumps(data,indent=2),encoding='utf-8')
for r in rows: print(r['id'],r.get('status_code'),r.get('error','OK'))

inputs=[
 r'C:\Users\brian\Documents\Codex\2026-11-04\task-4\source\b-theory-self-awareness-review.html',
 r'C:\Users\brian\Documents\Codex\2026-11-04\task-4\source\bundle\source-inventory.json',
 r'C:\Users\brian\Documents\Codex\2026-11-04\task-4\source\bundle\mathematical_checks.py',
 r'C:\Users\brian\Documents\Codex\2026-11-04\task-4\source\bundle\mathematical-checks.json',
 r'C:\Users\brian\Documents\Codex\2026-11-04\task-2\paper\01_foundations.tex',
 r'C:\Users\brian\Documents\Codex\2026-11-04\task-2\paper\03_causal.tex',
 r'C:\Users\brian\Documents\Codex\2026-11-04\task-2\results\draft-extracted.txt',
]
records=[]
for s in inputs:
    path=Path(s); b=path.read_bytes()
    records.append({'path':s,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),
                    'access_date_client':'2026-11-04','treatment':'read only; never overwritten'})
(ROOT/'outputs'/'iteration_01'/'sources'/'inherited_inputs.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
