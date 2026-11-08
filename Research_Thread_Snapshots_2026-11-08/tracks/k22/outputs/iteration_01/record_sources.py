"""Record non-sensitive research provenance, without fetching or modifying inputs."""
from pathlib import Path
from hashlib import sha256
import json

ROOT=Path(__file__).resolve().parent
SOURCES=ROOT/'sources'
entries=[
    ('Observation Refinement HTML','https://www.b-theory.com/manuscripts-html/observation-refinement/',
     SOURCES/'observation-refinement.html','Deep reading of sections 7-9,18-19 and appendix; primary question and allowed geometry.'),
    ('Observation Refinement source','https://www.b-theory.com/manuscripts-html/observation-refinement/source.zip',
     SOURCES/'observation-refinement-source.zip','Downloaded source archive; manuscript.tex identifies v0.5, 29 September 2026.'),
    ('Chacholski et al. (2021)','https://link.springer.com/article/10.1007/s41468-021-00066-2',
     SOURCES/'chacholski-et-al-2021.html','Primary full text; Definition 5.1, Corollaries 5.2,7.2, Theorem 8.6.'),
    ('Dey, Hirani, Krishnamoorthy (2011)','https://arxiv.org/html/1001.0338v3',
     SOURCES/'dey-hirani-krishnamoorthy-2011.html','Primary full text; section 4.2 and Theorem 5.2.'),
    ('Hatcher, Algebraic Topology, Chapter 2','https://pi.math.cornell.edu/~hatcher/AT/ATch2.pdf',
     None,'Web-reader text: Example 2.40, Examples 2.31-2.32, Proposition 2.33. No local PDF authored or compiled.'),
    ('Bjorner, Wachs, Welker, Poset fiber theorems','https://www.math.miami.edu/~wachs/papers/fibers.pdf',
     None,'Primary search extract of abstract and introductory fiber discussion; no proof here depends on this theorem.'),
]
data=[]
for title,url,path,scope in entries:
    row={'title':title,'url':url,'access_date':'2026-11-04','timezone':'Asia/Bangkok','reading_scope':scope}
    if path:
        row.update(snapshot=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=sha256(path.read_bytes()).hexdigest())
    else:
        row['snapshot']=None
    data.append(row)
prior=Path('C:/Users/brian/Documents/Codex/2026-11-04/task-4/source')
local=[]
for relative in ['b-theory-self-awareness-review.html','report.txt','bundle/source-inventory.json','bundle/mathematical-checks.json']:
    f=prior/relative
    local.append({'path':str(f),'sha256':sha256(f.read_bytes()).hexdigest(),'access':'read-only','access_date':'2026-11-04'})
(ROOT/'source-inventory.json').write_text(json.dumps({'sources':data,'inherited_inputs':local,
 'search_scope':['poset secondary differential torsion','K2,2 spectral sequence torsion','Moore space vertex deletion simplicial'],
 'priority_status':'Targeted comparison only; exact-specialization priority unresolved.'},indent=2),encoding='utf-8')
manifest=[]
for f in sorted(ROOT.rglob('*')):
    if f.is_file() and f.name!='file-manifest.json':
        manifest.append({'path':str(f.relative_to(ROOT)),'bytes':f.stat().st_size,'sha256':sha256(f.read_bytes()).hexdigest()})
(ROOT/'file-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('Recorded',len(data),'online sources and',len(manifest),'deliverable files.')
