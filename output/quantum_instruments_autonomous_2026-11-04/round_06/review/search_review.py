"""Bounded independent discovery search; floating QP values are not proofs."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import json,random,time
import numpy as np
from scipy.optimize import minimize

def partitions(f,n,depth):
 @lru_cache(None)
 def rec(xs,free,d):
  if len({f[x] for x in xs})==1:return ((xs,),)
  if not d:return ()
  out=set()
  for i in free:
   rem=tuple(j for j in free if j!=i)
   a=rec(tuple(x for x in xs if not x>>i&1),rem,d-1)
   b=rec(tuple(x for x in xs if x>>i&1),rem,d-1)
   out.update(tuple(sorted(p+q)) for p in a for q in b)
  return tuple(sorted(out))
 return rec(tuple(range(2**n)),tuple(range(n)),depth)

def energy(C):
 n=len(C);r=minimize(lambda q:q@C@q,np.ones(n)/n,jac=lambda q:2*C@q,
  bounds=[(0,1)]*n,constraints={'type':'eq','fun':lambda q:q.sum()-1,'jac':lambda q:np.ones(n)},
  method='SLSQP',options={'ftol':1e-12,'maxiter':100})
 assert r.success,r.message
 return float(r.fun),r.x

rng=random.Random(8606);started=time.monotonic();count=0;hit=None
# 256 exhaustive three-bit and at most 2000 seeded four-bit functions, <=120s.
cases=[(3,c) for c in range(256)]+[(4,rng.randrange(65536)) for _ in range(2000)]
for n,code in cases:
 if time.monotonic()-started>120:break
 f=tuple((code>>x)&1 for x in range(2**n));ps=partitions(f,n,n)
 counts=[tuple(sum(f[leaf[0]]==y for leaf in p) for y in (0,1)) for p in ps]
 K=min(max(c) for c in counts)
 if K<=1:continue
 values=[];matrices=[]
 for y in set(f):
  inds=[x for x in range(2**n) if f[x]==y];C=np.zeros((len(inds),len(inds)))
  for p in ps:
   look={x:j for j,leaf in enumerate(p) for x in leaf}
   C+=np.array([[look[i]==look[j] for j in inds] for i in inds],dtype=float)/len(ps)
  v,q=energy(C);values.append(v);matrices.append(C)
 count+=1
 if min(values)>1/K+1e-7:
  hit={'n':n,'code':code,'truth':f,'K':K,'partitions':ps,'profile_counts':counts,'uniform_energy':values,
       'elapsed':time.monotonic()-started};break
out={'functions_checked':count,'discovery':hit,'elapsed':time.monotonic()-started,
 'limits':'256 Boolean n3 plus at most2000 seeded n4,120s wall cap; uniform mixtures only; no universal negative claim'}
Path(__file__).with_name('search_review_results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='discovery'}))
print(None if hit is None else {k:v for k,v in hit.items() if k not in ['partitions','profile_counts']})
