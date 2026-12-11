"""Exact nonzero signed-surplus family at area 218, with finite coverage."""
import json,importlib.util,itertools,time
from pathlib import Path
from collections import Counter
from fractions import Fraction as Q
D=Path(__file__).resolve().parents[1];ROOT=D.parent;H=ROOT/'handoff/review-work/recoverable-memory-s7-area216-1af3c9bd'
def mod(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
old=mod('templates',H/'templates.py');prior=mod('support',H/'prepare.py');r=mod('independent',H/'independent.py')
def table(extras):
 M=[[int(i!=j)+extras.count((i,j))for j in range(6)]for i in range(6)]
 inv=old.inverse(M);scale=1
 from math import lcm
 for row in inv:
  for x in row:scale=lcm(scale,x.denominator)
 A=[[int(x*scale)for x in row]for row in inv]
 rect=[];words=[]
 for w in itertools.product(range(3),repeat=6):
  a=[i for i,x in enumerate(w)if x==0];b=[i for i,x in enumerate(w)if x==1]
  if sum(A[j][i]for i in a for j in b)==scale:
   rect.append(tuple(i*6+j for i in a for j in b));words.append(''.join(map(str,w)))
 by=[[i for i,cs in enumerate(rect)if t in cs]for t in range(36)];options=set();nodes=0
 def dfs(left,used):
  nonlocal nodes
  nodes+=1
  if nodes>1000000:raise RuntimeError('local finite node cap')
  if len(used)==6:
   if not any(left):options.add(tuple(sorted(words[i]for i in used)))
   return
  best=None
  for t,k in enumerate(left):
   if k:
    pool=[i for i in by[t]if i not in used and all(left[v]for v in rect[i])]
    if len(pool)<k:return
    if best is None or len(pool)<len(best):best=pool
  if best is None:return
  for i in best:
   after=left.copy()
   for t in rect[i]:after[t]-=1
   dfs(after,used+[i])
 dfs(sum(M,[]),[])
 return dict(extras=extras,matrix=M,scale=scale,inverse=A,eligible=len(words),nodes=nodes,options=sorted(options))
single=table([(0,1)]);parallel=table([(0,1),(0,2)])
assert len(single['options'])==72
(D/'results/memory218-tables.json').write_text(json.dumps(dict(single=single,parallel=parallel),indent=2)+'\n')
print('tables',[(d['eligible'],len(d['options']),d['nodes'])for d in [single,parallel]],flush=True)
T=list(itertools.permutations(range(7),3));tid={t:i for i,t in enumerate(T)}
ones=sum(1<<(5*i)for i in range(210));guard=16*ones
W=[w for w in itertools.product(range(3),repeat=7)if len(set(w))==3];wid={w:i for i,w in enumerate(W)}
score=[sum(1<<(5*tid[t])for t in itertools.product(*[[x for x in range(7)if w[x]==i]for i in range(3)]))for w in W]
fibers=[[{j for j,w in enumerate(W)if w[x]==i}for i in range(3)]for x in range(7)]
star=[(0,a,x)for a in [1,2]for x in range(3,7)]
def even(t):return sum(t[i]>t[j]for i in range(3)for j in range(i+1,3))%2==0
def domain(x,ex):
 groups={i:[t for t in ex if x in t and t.index(x)==i]for i in range(3)};result=[]
 for i,ts in groups.items():
  if not ts:continue
  a,b=[c for c in range(3)if c!=i]
  palette=[a,b,i]
  if len(ts)==1:coords=[ts[0][a],ts[0][b]]+[z for z in range(7)if z not in ts[0]];opts=single['options']
  else:
   assert len(ts)==2
   if ts[0][a]==ts[1][a]:lead=[ts[0][a],ts[0][b],ts[1][b]]
   else:
    assert ts[0][b]==ts[1][b]
    palette=[b,a,i];lead=[ts[0][b],ts[0][a],ts[1][a]]
   coords=lead+[z for z in range(7)if z!=x and z not in lead];opts=parallel['options']
  for opt in opts:
   rows=set()
   for text in opt:
    w=[i]*7
    for z,c in zip(coords,text):w[z]=palette[int(c)]
    rows.add(wid[tuple(w)])
   assert len(rows)==6
   result.append((i,frozenset(rows)))
 return result
# All 6561 surplus tables are distinct. Both sign choices can be normalized by
# an origin transposition. Stabilize center0, anchors{1,2}, outside{3,4,5,6}.
raw={tuple(sorted(t[k:]+t[:k]for t,k in zip(star,ks)))for ks in itertools.product(range(3),repeat=8)};assert len(raw)==6561
transforms=[]
for anchors in [(1,2),(2,1)]:
 for tail in itertools.permutations(range(3,7)):
  p=(0,)+anchors+tail
  for c in itertools.permutations(range(3)):
   if even(c):transforms.append((p,c))
assert len(transforms)==144
# Unlike the edge-star case, swapping anchors does not reverse either face's
# orientation, so only even origin permutations preserve the fixed positive sign.
def solve(ex):
 budget=ones+sum(1<<(5*tid[t])for t in ex)
 def fits(rows):return (guard+budget-sum(score[j]for j in rows))&guard==guard
 domains={x:[(i,rows)for i,rows in domain(x,ex)if fits(rows)]for x in range(3,7)}
 nodes=0;survivors=[]
 def visit(xs):
  def dfs(k,choices,rows):
   nonlocal nodes
   nodes+=1
   if nodes>1000000:raise RuntimeError('join node cap')
   if k==len(xs):return 1
   x=xs[k];count=0
   for i,new in domains[x]:
    if any((old&fibers[x][i])!=(new&fibers[y][j])for y,j,old in choices):continue
    union=rows|new
    if len(union)>20 or not fits(union):continue
    count+=dfs(k+1,choices+[(x,i,new)],union)
   return count
  return dfs(0,[],frozenset())
 core=list(range(3,7));count=visit(core)
 if count:return dict(status='unresolved leaf joins',counts=count,nodes=nodes,domain_sizes={x:len(d)for x,d in domains.items()})
 for x in reversed(list(core)):
  if visit([y for y in core if y!=x])==0:core.remove(x)
 control=[visit([y for y in core if y!=x])for x in core]
 assert all(control)
 return dict(status='excluded',core=core,deletion_positive_counts=control,nodes=nodes,domain_sizes={x:len(d)for x,d in domains.items()})
unseen=set(raw);blocks=[]
while unseen:
 ex=min(unseen);orbit={tuple(sorted(tuple(p[t[i]]for i in c)for t in ex))for p,c in transforms}
 assert orbit<=unseen
 unseen-=orbit;cert=solve(ex);blocks.append(dict(extras=ex,orbit_size=len(orbit),certificate=cert))
 print(len(blocks),len(unseen),cert,flush=True)
 (D/'results/memory218-checkpoint.json').write_text(json.dumps(dict(blocks=blocks,unseen=len(unseen)),indent=2))
out=dict(scope='area218 nonzero signed surplus',raw_tables=6561,group_size=144,classes=len(blocks),covered=sum(x['orbit_size']for x in blocks),status_counts=dict(Counter(x['certificate']['status']for x in blocks)),blocks=blocks,binary_weights=prior.cochains())
assert out['covered']==6561
(D/'results/memory218.json').write_text(json.dumps(out,indent=2)+'\n')
