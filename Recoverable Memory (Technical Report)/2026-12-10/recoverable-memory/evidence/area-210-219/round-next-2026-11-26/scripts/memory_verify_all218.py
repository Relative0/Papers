"""Independent row-mask joins with ordinary integer counts, plus orbit coverage.
No packed base-32 score comparisons and no inherited pair-compatibility graph.
"""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import itertools,importlib.util,json,hashlib,math,time
D=Path(__file__).resolve().parents[1];H=D.parent/'handoff/review-work/recoverable-memory-s7-area216-1af3c9bd'
s=importlib.util.spec_from_file_location('m',H/'templates.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
options={k:m.generate(k)['options']for k in [1,2]};assert [len(options[k])for k in [1,2]]==[72,144]
W=[w for w in itertools.product(range(3),repeat=7)if len(set(w))==3];wi={w:j for j,w in enumerate(W)};T=list(itertools.permutations(range(7),3));ti={t:j for j,t in enumerate(T)}
cells=[tuple(ti[t]for t in itertools.product(*[[x for x in range(7)if w[x]==i]for i in range(3)]))for w in W]
fiber=[[sum(1<<j for j,w in enumerate(W)if w[x]==i)for i in range(3)]for x in range(7)]
hit=[sum(1<<j for j,cs in enumerate(cells)if t in cs)for t in range(210)]
def bits(mask):
 while mask:
  b=mask&-mask;yield b.bit_length()-1;mask-=b
@lru_cache(None)
def domain(x,extra):
 result=[]
 for role in range(3):
  group=[t for t in extra if t[role]==x]
  if not group:continue
  a,b=[i for i in range(3)if i!=role];t=group[0]
  if len(group)==2:assert (group[1][a],group[1][b])==(t[b],t[a])
  coords=[t[a],t[b]]+[y for y in range(7)if y not in t]
  for opt in options[len(group)]:
   ids=[]
   for text in opt:
    row=[role]*7
    for y,v in zip(coords,text):row[y]=(a,b,role)[int(v)]
    ids.append(wi[tuple(row)])
   mask=sum(1<<j for j in ids);assert mask.bit_count()==6
   result.append((role,mask))
 assert len(result)==144
 return tuple(result)
# Independent inclusion-exclusion count of triangle multisets with full support.
choose=lambda n,k:math.comb(n,k)if n>=k else 0
full_count=sum((-1)**k*math.comb(7,k)*choose(choose(7-k,3)+3,4)for k in range(8));assert full_count==25655
geos=json.loads((D/'results/memory-geometries.json').read_text())['geometries'];all_points=list(itertools.permutations(range(7)));covered_geos=set();results=[];started=time.monotonic()
completions=json.loads((D/'results/memory-completions.json').read_text())['records'];completion_map={(x['block'],x['join_index']):x for x in completions}
for gi,geo in enumerate(geos):
 geom=tuple(map(tuple,geo['triangles']));orbit={tuple(sorted(tuple(sorted(p[x]for x in t))for t in geom))for p in all_points};assert not covered_geos&orbit;covered_geos|=orbit
 stabilizer=[p for p in all_points if tuple(sorted(tuple(sorted(p[x]for x in t))for t in geom))==geom];assert len(stabilizer)*len(orbit)==5040
 # Generate pairs by fixed point and fixed role, independent of parity code.
 local=[{tuple(sorted(t for t in itertools.permutations(tri)if t[role]==x))for x in tri for role in range(3)}for tri in geom]
 assert all(len(p)==9 for p in local)
 raw={tuple(sorted(sum((list(pair)for pair in choices),[])))for choices in itertools.product(*local)};covered=set()
 data=json.loads((D/'results'/f'memory-geo-{gi:02}.json').read_text());assert data['unseen_count']==0 and len(raw)==data['raw_tables']
 stats=Counter();joins_total=0
 for bi,block in enumerate(data['blocks']):
  ex=tuple(map(tuple,block['extras']));orb={tuple(sorted(tuple(p[t[i]]for i in c)for t in ex))for p in stabilizer for c in itertools.permutations(range(3))};assert orb<=raw and not covered&orb and len(orb)==block['orbit_size'];covered|=orb
  cap=[1]*210
  for t in ex:cap[ti[t]]+=1
  domains={x:domain(x,tuple(t for t in ex if x in t))for x in geo['leaves']}
  def visit(xs,collect=False):
   count=0;solutions=[]
   def dfs(k,used,closed,sc,choices):
    nonlocal count
    if time.monotonic()-started>480:raise RuntimeError('480-second independent cap')
    if k==len(xs):
     count+=1
     if collect:solutions.append((tuple(choices),used,sc))
     return
    x=xs[k]
    for role,opt in domains[x]:
     if used&fiber[x][role]&~opt or opt&closed&~used:continue
     union=used|opt
     if union.bit_count()>20:continue
     nxt=sc.copy();ok=True
     for j in bits(opt&~used):
      for t in cells[j]:
       nxt[t]+=1
       if nxt[t]>cap[t]:ok=False;break
      if not ok:break
     if ok:dfs(k+1,union,closed|fiber[x][role],nxt,choices+[(x,role)])
   dfs(0,0,0,[0]*210,[]);return count,solutions
  cert=block['certificate']
  if cert['status']=='excluded leaf core':
   assert visit(cert['core'])[0]==0
   controls=[visit([x for x in cert['core']if x!=y])[0]for y in cert['core']];assert controls==cert['single_deletion_positive_counts'];stats['leaf cores']+=1
  else:
   n,solutions=visit(geo['leaves'],True);assert n==cert['joins'];joins_total+=n
   norm=[];solutions.sort(key=lambda s:(s[0],list(bits(s[1]))))
   for ji,(choices,used,sc)in enumerate(solutions):
    ids=list(bits(used));norm.append([list(choices),ids]);rem=[c-v for c,v in zip(cap,sc)];marker=cert['blocked_target_indices'][ji]
    if marker==-1:assert sum(rem)>12*(20-len(ids));stats['area blocks']+=1;continue
    closed=0
    for x,role in choices:closed|=fiber[x][role]
    if marker>=0:
     assert rem[marker]>0
     assert not any(all(rem[t]>0 for t in cells[j])for j in bits(hit[marker]&~(closed|used)));stats['blocked joins']+=1
    else:
     assert marker==-2 and gi==17
     c=completion_map[bi,ji]
     assert sorted(wi[tuple(w)]for w in c['fixed_rows'])==ids and c['remaining']==rem and c['slots']==20-len(ids)
     available=[j for j in range(len(W))if not((closed|used)>>j&1)and all(rem[t]>0 for t in cells[j])]
     assert available==sorted(wi[tuple(w)]for w in c['candidate_rows']);assert c['status']=='exhausted';stats['residual CNF joins']+=1
   assert hashlib.sha256(json.dumps(norm,separators=(',',':')).encode()).hexdigest()==cert['join_sha256']
  stats['classes']+=1
 assert covered==raw
 results.append(dict(geometry=gi,raw_tables=len(raw),classes=len(data['blocks']),full_leaf_joins=joins_total,checks=dict(stats)))
 (D/'results/memory-all218-independent.json').write_text(json.dumps(dict(geometries=results,point_multisets=full_count),indent=2)+'\n')
 print('PASS geometry',gi,dict(stats),flush=True)
assert len(covered_geos)==full_count
proofs=json.loads((D/'results/memory-residual-proofs.json').read_text());assert proofs['cases']==22
assert all('s VERIFIED'in (D/'results'/f'memory-residual-{j:02}-check.log').read_text()for j in range(22))
print('PASS all 22 geometries, 7091 classes, exact joins and 22 residual proofs',flush=True)
