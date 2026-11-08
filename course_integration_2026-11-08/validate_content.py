"""Check actual mathematical examples, download fidelity, and built local links."""
from pathlib import Path
from itertools import product,combinations
from urllib.parse import urlsplit,unquote
from lxml import html
import json,hashlib,zipfile,tempfile,subprocess,sys
H=Path(__file__).resolve().parent
S=Path(r'C:\Users\brian\Documents\B-Theory\Website')
B=H.parent/'output/tensor_logic_autonomous_2026-11-04/technical_report_2026-11-05/companion_note'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(B/'source/main.tex')==sha(S/'public/manuscripts-html/observable-answers/main.tex')
assert sha(B/'source/main.pdf')==sha(S/'public/manuscripts/observable-answers-v1.1-2026-11-08.pdf')
assert sha(B/'code/policy_checker.py')==sha(H/'lab/observable_answers_lab/policy_checker.py')
for b in range(4):
 k=2**b
 # Essential coordinates force all b+k tests statically; verify witnesses directly.
 def f(x):
  index=sum(x[i]*2**(b-1-i) for i in range(b))
  return x[b+index]
 witnesses=[False]*(b+k)
 for x in product((0,1),repeat=b+k):
  for j in range(b+k):
   y=list(x);y[j]^=1
   if f(x)!=f(y):witnesses[j]=True
  index=sum(x[i]*2**(b-1-i) for i in range(b))
  assert x[b+index]==f(x)
 assert all(witnesses)
 assert min(b-r+2**r for r in range(b+1))==b+1
# Covering example: no free information, X/Y/R prices 1/1/3.
states=list(product((0,1),repeat=2));target=[int(x or y) for x,y in states]
sensors=[[x for x,y in states],[y for x,y in states],target]
def sufficient(J):
 return all(target[i]==target[j] or any(s[i]!=s[j] for n,s in enumerate(sensors) if n in J) for i in range(4) for j in range(4))
best=min(sum((1,1,3)[j] for j in J) for r in range(4) for J in combinations(range(3),r) if sufficient(J))
assert best==2 and not sufficient((0,)) and sufficient((0,1))
links=0
routes=['learn/observable-answers/index.html','observable-answers/index.html','manuscripts-html/observable-answers/index.html']
routes += ['learn/observable-answers/'+x['id']+'/index.html' for x in json.loads((S/'src/data/observable-answers-course.json').read_text(encoding='utf-8'))]
for route in routes:
 p=S/'dist'/route;doc=html.parse(str(p))
 for href in doc.xpath('//a/@href|//link/@href|//script/@src|//img/@src'):
  parts=urlsplit(href)
  if parts.scheme or parts.netloc:continue
  targetpath=(S/'dist'/unquote(parts.path).lstrip('/')) if parts.path.startswith('/') else p.parent/unquote(parts.path)
  if not parts.path:targetpath=p
  if targetpath.is_dir():targetpath=targetpath/'index.html'
  assert targetpath.is_file(),(route,href)
  if parts.fragment and targetpath.suffix=='.html':
   dest=doc if targetpath==p else html.parse(str(targetpath))
   assert dest.xpath('//*[@id=$v or @name=$v]',v=unquote(parts.fragment)),(route,href)
  links+=1
 for text in ['??','\ufffd']:assert text not in ''.join(doc.getroot().itertext())
with zipfile.ZipFile(S/'public/manuscripts-html/observable-answers/companion-v1.1.zip') as z:
 manifest=json.loads(z.read('companion_note/MANIFEST.json'))
 assert z.testzip() is None
 for n,d in manifest.items():assert hashlib.sha256(z.read('companion_note/'+n)).hexdigest()==d
with zipfile.ZipFile(S/'public/manuscripts-html/observable-answers/working-lab-v1.zip') as z:
 assert z.testzip() is None
 with tempfile.TemporaryDirectory(prefix='observable_course_') as tmp:
  z.extractall(tmp);root=Path(tmp)/'observable_answers_lab'
  result=subprocess.run([sys.executable,'-B',str(root/'worked_lab.py')],cwd=root,check=True,capture_output=True,text=True)
  assert 'PASS' in result.stdout
report={'status':'PASS','local_links_and_fragments_checked':links,'source_and_pdf':'Exact reviewed v1.1 hashes match','cover_cost':best,'address_b':list(range(4)),'lab':'Two valid policies, three corruptions; executed from downloaded ZIP','companion':'All packaged manifest hashes match','review_scope':'Mathematical examples and programmatic browser checks; human teaching/accessibility review remains open'}
(H/'content-validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

