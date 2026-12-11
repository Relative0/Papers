"""Exact area-217 on-star exclusion; stdlib, bounded by finite enumerations."""
import sys,json,importlib.util
from pathlib import Path
from itertools import permutations,product
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
H=ROOT/'handoff'/'review-work'
OUT=Path(__file__).resolve().parents[1]/'results'
def module(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
r=module('r',H/'recoverable-memory-s7-area216-1af3c9bd/independent.py')
data=json.loads((H/'recoverable-memory-s7-area216-1af3c9bd/templates.json').read_text())
r.OPTIONS={};local={}
for d in data:
 opt,stats=r.local_replay(d);r.OPTIONS[d['kind']]=opt;local[d['kind']]=stats
# Positive control independent of missing original 21-row file: cyclic translates
# of all three origin rotations of one balanced base row; find base by finite scan.
control=None
for base in product(range(3),repeat=7):
 if Counter(base)!=Counter({0:3,1:2,2:2}):continue
 rows={tuple((base[(x-shift)%7]+c)%3 for x in range(7)) for shift in range(7) for c in range(3)}
 if len(rows)==21 and all(any(all(w[x]==i for i,x in enumerate(t)) for w in rows) for t in r.T):
  control=sorted(rows);break
assert control is not None
histories=sum(next(w for w in control if all(w[p[i]]==i for i in range(3)))[p[j]]==j for p in permutations(range(7)) for j in range(3))
assert histories==15120
# Fix positive signed star edge 01, pair triangle 012. Global origin and point
# relabelings put every on-star case here; retain all 2187 raw parameter choices.
star=[(0,1,x) for x in range(2,7)]
even=lambda t:sum(t[i]>t[j] for i in range(3) for j in range(i+1,3))%2==0
rot=lambda t,k:t[k:]+t[:k]
pairs=[(e,o) for e in permutations((0,1,2)) if even(e) for o in permutations((0,1,2)) if not even(o)]
raw=[tuple(sorted([rot(t,k) for t,k in zip(star,ks)]+list(pair))) for ks in product(range(3),repeat=5) for pair in pairs]
universe=set(raw);assert len(raw)==2187 and len(universe)==1458
transforms=[]
for swap in (0,1):
 for tail in permutations(range(3,7)):
  p=(1,0,2)+tail if swap else (0,1,2)+tail
  for c in permutations(range(3)):
   if even(c)==(swap==0):transforms.append((p,c))
assert len(transforms)==144
unseen=set(universe);blocks=[]
while unseen:
 ex=min(unseen)
 orbit={tuple(sorted(tuple(p[t[i]] for i in c) for t in ex)) for p,c in transforms}
 assert orbit<=universe and orbit<=unseen
 unseen-=orbit
 # Adding the pair triangle a second time ensures exactly four degree-one leaves.
 cert=r.check_profile(star+[(0,1,2)],list(ex))
 blocks.append(dict(extras=ex,orbit_size=len(orbit),certificate=cert))
 print(len(blocks),len(unseen),cert,flush=True)
result=dict(scope='area 217; even/odd pair lies on signed star triangle',raw_parameters=len(raw),distinct_surplus_multisets=len(universe),symmetry_group=len(transforms),classes=len(blocks),covered=sum(b['orbit_size'] for b in blocks),local=local,control_rows=control,control_histories=histories,blocks=blocks)
assert result['covered']==1458
(OUT/'memory217.json').write_text(json.dumps(result,indent=2)+'\n')
