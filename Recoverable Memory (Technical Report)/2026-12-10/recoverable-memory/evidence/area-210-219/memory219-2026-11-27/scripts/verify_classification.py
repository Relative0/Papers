"""Second census from signed-unit multisets, plus structural and row checks."""
from pathlib import Path
from itertools import combinations,combinations_with_replacement,product
from collections import Counter
import json
D=Path(__file__).resolve().parents[1];F=list(combinations(range(7),3));E=list(combinations(range(1,7),2))
units=[(i,s)for i in range(15)for s in (-1,1)];anchored=set()
for length in range(4):
 for terms in combinations_with_replacement(units,length):
  u=[0]*15
  for i,s in terms:u[i]+=s
  anchored.add(tuple(u))
assert len(anchored)==4991
hits={};counts=Counter()
def parity(v):return (-1)**sum(v[i]>v[j]for i in range(len(v))for j in range(i+1,len(v)))
for u in anchored:
 edges=dict(zip(E,u));values={}
 for face in F:
  a,b,c=face;values[face]=edges[b,c]if a==0 else edges[b,c]+edges[a,b]-edges[a,c]
 norm=sum(map(abs,values.values()))
 if norm>9 or norm%2==0:continue
 support=[set(t)for t,v in values.items()if v];common=set.intersection(*support)
 assert set(values.values())<={-1,0,1}
 if norm==5:
  assert len(common)==2;a,b=sorted(common)
  expected={t:int((t[1],t[2])==(a,b))-int((t[0],t[2])==(a,b))+int((t[0],t[1])==(a,b))for t in F}
 elif norm==9:
  assert len(common)==1;apex=next(iter(common));vertices=set(range(7))-{apex};edgeset={frozenset(s-{apex})for s in support}
  adj={x:{next(iter(e-{x}))for e in edgeset if x in e}for x in vertices};assert all(len(v)==3 for v in adj.values())
  colors={min(vertices):0};pending=list(colors)
  while pending:
   x=pending.pop()
   for y in adj[x]:
    if y in colors:assert colors[y]!=colors[x]
    else:colors[y]=1-colors[x];pending.append(y)
  A={x for x in vertices if colors[x]==0};B=vertices-A;assert len(A)==len(B)==3
  assert edgeset=={frozenset((a,b))for a in A for b in B}
  expected={t:0 for t in F}
  for a in A:
   for b in B:expected[tuple(sorted((apex,a,b)))]=parity((apex,a,b))
 else:raise AssertionError('unexpected odd norm')
 ratio=next(values[t]*expected[t]for t in F if expected[t]);assert ratio in (-1,1)and all(values[t]==ratio*expected[t]for t in F)
 hits[u]=tuple(values[t]for t in F);counts[norm]+=1
saved=json.loads((D/'results/classification.json').read_text());assert hits=={tuple(x['u']):tuple(x['D'])for x in saved['signed_hits']}
checks=0
for w in product(range(3),repeat=7):
 v={t:parity([w[x]for x in t])if len({w[x]for x in t})==3 else 0 for t in F}
 for a,b,c,d in combinations(range(7),4):assert v[b,c,d]-v[a,c,d]+v[a,b,d]-v[a,b,c]==0;checks+=1
result=dict(anchored_vectors=len(anchored),odd_norm_hits=dict(sorted(counts.items())),structural_support_and_signs_verified=True,all_ternary_rows=3**7,row_tetrahedron_identities=checks,complete=True)
(D/'results/classification-independent.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS independent signed-unit census and structural classification;',checks,'row tetrahedron identities')
