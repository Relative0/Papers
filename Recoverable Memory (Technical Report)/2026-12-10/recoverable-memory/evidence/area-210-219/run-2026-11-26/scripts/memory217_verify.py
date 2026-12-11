"""Second exact join: direct integer capacities; independent lifting and joins."""
import json,importlib.util,sys
from pathlib import Path
from itertools import permutations,product
from collections import Counter
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parents[1]
h=R/'handoff/review-work/recoverable-memory-s7-area216-1af3c9bd'
s=importlib.util.spec_from_file_location('t',h/'templates.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
a=m.generate(1);assert a['eligible']==122 and len(a['options'])==72
saved=json.loads((h/'templates.json').read_text())[0];assert json.loads(json.dumps(a))==saved
stem=sys.argv[1] if len(sys.argv)>1 else 'memory217'
cert=json.loads((D/'results'/(stem+'.json')).read_text())
words=list(product(range(3),repeat=7));targets=list(permutations(range(7),3))
cover={w:Counter({t:1 for t in targets if all(w[x]==i for i,x in enumerate(t))}) for w in words if len(set(w))==3}
def dom(x,t):
 i=t.index(x);j,k=[v for v in range(3) if v!=i];coords=[t[j],t[k]]+[v for v in range(7) if v not in t]
 out=[]
 for opt in a['options']:
  rows=set()
  for text in opt:
   w=[i]*7
   for v,s in zip(coords,text):w[v]=(j,k,i)[int(s)]
   rows.add(tuple(w))
  assert len(rows)==6
  out.append((i,frozenset(rows)))
 return out
checks=[]
for b in cert['blocks']:
 ex=list(map(tuple,b['extras']));core=b['certificate']['core'];cap=Counter({t:1 for t in targets});cap.update(ex)
 domains={x:dom(x,next(t for t in ex if x in t)) for x in core}
 def dfs(xs,chosen,rows):
  if not xs:return 1
  x=xs[0];count=0
  for i,new in domains[x]:
   if any(frozenset(w for w in old if w[x]==i)!=frozenset(w for w in new if w[y]==j) for y,j,old in chosen):continue
   union=rows|new
   if len(union)>20:continue
   sc=Counter()
   for w in union:sc.update(cover[w])
   if any(n>cap[t] for t,n in sc.items()):continue
   count+=dfs(xs[1:],chosen+[(x,i,new)],union)
  return count
 assert dfs(core,[],frozenset())==0
 positive=[dfs([x for x in core if x!=y],[],frozenset()) for y in core]
 assert positive==b['certificate']['single_deletion_positive_counts']
 checks.append(positive)
# Check supplied new control by explicit histories with encoder blind to origin.
rows=list(map(tuple,cert['control_rows']));n=0
for p in permutations(range(7)):
 j=next(j for j,w in enumerate(rows) if all(w[p[i]]==i for i in range(3)))
 for i in range(3):assert rows[j][p[i]]==i;n+=1
assert n==15120
out=dict(classes_checked=len(checks),integer_capacity_checks='pass',independent_template_nodes=a['nodes'],history_checks=n,deletion_positive_counts=checks)
(D/'results'/(stem+'-verify.json')).write_text(json.dumps(out,indent=2)+'\n');print(out)
