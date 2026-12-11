"""Independent alternate-order exhaustive check and signed S7 orbit census."""
from pathlib import Path
from itertools import combinations
from collections import Counter,deque
import json,time,hashlib
D=Path(__file__).resolve().parent;deadline=time.monotonic()+30
edges_cpp=[(i,j)for j in range(2,7)for i in range(1,j)]
edges=list(combinations(range(1,7),2));index={e:i for i,e in enumerate(edges)}
triples=list(combinations(range(7),3));four=list(combinations(range(7),4));a=[0]*15
triples_inner=list(combinations(range(1,7),3));end={i:[]for i in range(15)}
for i,j,k in triples_inner:
 ids=(index[i,j],index[i,k],index[j,k]);end[max(ids)].append(ids)
expected={}
for line in (D/'memory220-cocycles.txt').read_text().splitlines():
 n,s=line.split();key=tuple(int(c)-2 for c in s);assert key not in expected;expected[key]=int(n)
found={};covered=nodes=0
def dfs(d,cost):
 global covered,nodes
 nodes+=1
 if nodes%4096==0:assert time.monotonic()<deadline
 if d==15:
  covered+=1;b={e:a[i]for i,e in enumerate(edges)};found[tuple(b[e]for e in edges_cpp)]=cost;return
 for value in range(-2,3):
  a[d]=value;vals=[a[z]-a[y]+a[x]for x,y,z in end[d]];new=cost+abs(value)+sum(map(abs,vals))
  if new>10 or any(abs(v)>2 for v in vals):covered+=5**(14-d)
  else:dfs(d+1,new)
dfs(0,0);assert covered==5**15 and found==expected
def expand(key):
 b=dict(zip(edges_cpp,key))
 return tuple(b[j,k]if i==0 else b[j,k]-b[i,k]+b[i,j]for i,j,k in triples)
catalog={expand(k):n for k,n in expected.items()};assert len(catalog)==1065
ti={t:i for i,t in enumerate(triples)}
for f,n in catalog.items():
 assert sum(map(abs,f))==n
 for i,j,k,l in four:assert f[ti[j,k,l]]-f[ti[i,k,l]]+f[ti[i,j,l]]-f[ti[i,j,k]]==0
def star(edge):
 def b(i,j):return int((i,j)==edge)
 return tuple(b(j,k)-b(i,k)+b(i,j)for i,j,k in triples)
for e in combinations(range(7),2):
 for sign in (-1,1):
  f=tuple(sign*v for v in star(e));assert catalog[f]==5
  assert catalog[tuple(2*v for v in f)]==10
generators=[]
for k in range(6):
 p=list(range(7));p[k],p[k+1]=p[k+1],p[k];mapping=[]
 for t in triples:
  q=[p[x]for x in t];inversions=sum(q[i]>q[j]for i in range(3)for j in range(i+1,3));mapping.append((ti[tuple(sorted(q))],(-1)**inversions))
 generators.append(mapping)
seen=set();orbits=[]
for seed in sorted(catalog):
 if seed in seen:continue
 todo=deque([seed]);orbit={seed};seen.add(seed)
 while todo:
  f=todo.popleft()
  images=[tuple(sign*f[i]for i,sign in mapping)for mapping in generators]+[tuple(-v for v in f)]
  for g in images:
   assert g in catalog
   if g not in seen:seen.add(g);orbit.add(g);todo.append(g)
 n=catalog[seed];orbits.append(dict(norm=n,size=len(orbit),support=sum(bool(x)for x in seed),absolute_coefficients=dict(Counter(map(abs,seed))),representative={''.join(map(str,t)):v for t,v in zip(triples,seed)if v}))
fixed={tuple(map(int,s))for s in ['012','013','014','015','126','136','146','156']}
f=tuple(-int(t in fixed)for t in triples);assert catalog[f]==8
assert sum(o['norm']==8 for o in orbits)==1
search=json.loads((D/'memory220-cocycle-search.json').read_text());assert search['complete']and search['covered_assignments']==5**15 and search['remaining_assignments']==0
receipt=dict(complete=True,independent_alternate_order=True,covered_assignments=covered,total_assignments=5**15,nodes=nodes,catalog_sha256=hashlib.sha256((D/'memory220-cocycles.txt').read_bytes()).hexdigest(),norm_counts=dict(sorted(Counter(catalog.values()).items())),symmetry='S7 acting on oriented triangles, together with global sign from an odd role permutation',orbits=orbits,incidence220_possible_norms=[0,8,10],norm8_fixed_support_verified=True,scope='Necessary signed-surplus classification only; no decoder existence assertion.')
(D/'memory220-cocycle-check.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('PASS independent exhaustive census:',len(catalog),'cocycles; orbits',[(o['norm'],o['size'],o['support'])for o in orbits])
