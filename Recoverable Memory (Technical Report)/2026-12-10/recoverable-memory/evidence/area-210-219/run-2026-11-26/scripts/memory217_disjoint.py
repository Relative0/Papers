"""Bounded actual-row area-217 search with pair triangle disjoint from star edge."""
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
# Fix positive signed star edge 01. The specified pair triangle represents its
# intersection geometry; retain all 2187 raw parameter choices.
star=[(0,1,x) for x in range(2,7)]
even=lambda t:sum(t[i]>t[j] for i in range(3) for j in range(i+1,3))%2==0
rot=lambda t,k:t[k:]+t[:k]
pair_triangle=(2,3,4)
pairs=[(e,o) for e in permutations(pair_triangle) if even(e) for o in permutations(pair_triangle) if not even(o)]
raw=[tuple(sorted([rot(t,k) for t,k in zip(star,ks)]+list(pair))) for ks in product(range(3),repeat=5) for pair in pairs]
universe=set(raw);assert len(raw)==len(universe)==2187
transforms=[]
for p in permutations(range(7)):
 if set(p[:2])!={0,1} or {p[x] for x in pair_triangle}!=set(pair_triangle):continue
 swap=int(p[0]==1)
 for c in permutations(range(3)):
  if even(c)==(swap==0):transforms.append((p,c))
assert len(transforms)==72
# Full 20-row completion after the two forced clean six-row slices.
a=module('actual',H/'recoverable-memory-s7-area216-1af3c9bd/search.py')
from time import monotonic
class Cutoff(Exception):pass
def actual_search(ex):
 start=monotonic();nodes=0;fills=0;complete_joins=0
 extra=sum(1<<a.tid[t] for t in ex)
 leaves=[x for x in range(7) if sum(x in t for t in ex)==1]
 assert leaves==[5,6]
 domains={x:[(next(t for t in ex if x in t).index(x),o) for o in a.lifted(x,next(t for t in ex if x in t).index(x),next(t for t in ex if x in t),1)] for x in leaves}
 def tick():
  nonlocal nodes
  nodes+=1
  if nodes>50000 or monotonic()-start>2:raise Cutoff
 def fill(used,closed,seen,twice):
  nonlocal fills
  tick();fills+=1
  slots=20-used.bit_count()
  if seen==a.ALL and twice==extra:return used if slots==0 else None
  if slots<=0:return None
  if (a.ALL^seen).bit_count()+(extra^twice).bit_count()>12*slots:return None
  pool=[j for j in range(len(a.words)) if (1<<j)&(closed|used)==0 and a.rect[j]&seen&(~extra|twice)==0]
  best=None
  for z in a.items((a.ALL^seen)|(extra^twice)):
   opts=[j for j in pool if a.rect[j]&(1<<z)]
   if not opts:return None
   if best is None or len(opts)<len(best):best=opts
  for j in best:
   nxt=a.advance(seen,twice,1<<j,extra)
   if nxt:
    got=fill(used|1<<j,closed,*nxt)
    if got is not None:return got
  return None
 def join(k,used,closed,seen,twice):
  nonlocal complete_joins
  tick()
  if k==2:
   complete_joins+=1;return fill(used,closed,seen,twice)
  x=leaves[k]
  for i,o in domains[x]:
   if used&a.fiber[x][i]&~o or (o&~used)&closed:continue
   u=used|o
   if u.bit_count()>20:continue
   nxt=a.advance(seen,twice,o&~used,extra)
   if nxt:
    got=join(k+1,u,closed|a.fiber[x][i],*nxt)
    if got is not None:return got
  return None
 try:
  found=join(0,0,0,0,0);status='exhausted' if found is None else 'found'
 except Cutoff:found=None;status='cutoff'
 rows=None
 if found is not None:
  rows=[a.words[j] for j in a.items(found)]
  assert len(rows)==20
  assert all(sum(all(w[x]==i for i,x in enumerate(t)) for w in rows)==1+(t in ex) for t in a.ts)
 return dict(status=status,nodes=nodes,fill_nodes=fills,complete_joins=complete_joins,seconds_cap=2,node_cap=50000,rows=rows)
unseen=set(universe);blocks=[]
while unseen:
 ex=min(unseen)
 orbit={tuple(sorted(tuple(p[t[i]] for i in c) for t in ex)) for p,c in transforms}
 assert orbit<=universe and orbit<=unseen
 unseen-=orbit
 # Adding the pair triangle a second time ensures exactly four degree-one leaves.
 cert=actual_search(ex)
 blocks.append(dict(extras=ex,orbit_size=len(orbit),certificate=cert))
 (OUT/'memory217-disjoint-checkpoint.json').write_text(json.dumps(dict(blocks=blocks,unseen=len(unseen)),indent=2))
 print(len(blocks),len(unseen),cert,flush=True)
result=dict(scope='area 217; pair triangle is disjoint from the star edge',raw_parameters=len(raw),distinct_surplus_multisets=len(universe),symmetry_group=len(transforms),classes=len(blocks),covered=sum(b['orbit_size'] for b in blocks),local=local,control_rows=control,control_histories=histories,blocks=blocks)
assert result['covered']==2187
(OUT/'memory217-disjoint.json').write_text(json.dumps(result,indent=2)+'\n')
