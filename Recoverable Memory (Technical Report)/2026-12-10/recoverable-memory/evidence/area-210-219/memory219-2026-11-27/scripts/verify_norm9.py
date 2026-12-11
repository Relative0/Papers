"""Independent target-based symmetry orbits and ordinary integer row-union joins."""
from pathlib import Path
from itertools import permutations,product
from collections import Counter
import json,time,hashlib
D=Path(__file__).resolve().parents[1];R=D.parent
cases=json.loads((D/'results/norm9-joins.json').read_text());assert cases['complete']and cases['unseen_tables']==0
catalog={v['k']:v['options']for v in json.loads((D/'results/star-slices.json').read_text())}
assert [len(catalog[k])for k in range(4)]==[2,72,0,20]
words=[w for w in product(range(3),repeat=7)if len(set(w))==3]
row_cells={w:tuple(product(*[[p for p in range(7)if w[p]==r]for r in range(3)]))for w in words}
perms=list(permutations(range(3)));seen=set();records=[];started=time.monotonic();nodes=0
for ci,case in enumerate(cases['classes']):
 ex=tuple(map(tuple,case['extras']));assert len(ex)==len(set(ex))==9
 cap=Counter({t:1 for t in permutations(range(7),3)});cap.update(ex)
 # Transform actual ordered targets, independently of matrix color arithmetic.
 orbit=set()
 for left,right,swap in product(perms,perms,(0,1)):
  p={0:0}
  for i in range(3):p[1+i]=(4 if swap else 1)+left[i];p[4+i]=(1 if swap else 4)+right[i]
  for role_order in perms:
   if sum(role_order[i]>role_order[j]for i in range(3)for j in range(i+1,3))%2!=swap:continue
   new=[None]*9
   for t in ex:
    target=tuple(p[t[role_order[r]]]for r in range(3));a=next(v for v in target if v in (1,2,3));b=next(v for v in target if v in (4,5,6));new[3*(a-1)+b-4]=target.index(0)
   assert None not in new;orbit.add(tuple(new))
 assert len(orbit)==case['orbit_size']and not orbit&seen;seen|=orbit
 domains={}
 for x in range(1,7):
  domain=[]
  for role in range(3):
   local=[t for t in ex if t[role]==x];k=len(local)
   if k not in (1,3):continue
   # Choose the ordered residual axes by the common apex coordinate.
   first=local[0].index(0);second=3-role-first
   neighbors=sorted(t[second]for t in local);coords=[0]+neighbors+sorted(v for v in range(7)if v not in [x,0]+neighbors)
   assert len(coords)==6 and all(t[first]==0 for t in local)
   for template in catalog[k]:
    rows=[]
    for local_word in template:
     w=[role]*7
     for point,label in zip(coords,local_word):w[point]=[first,second,role][label]
     rows.append(tuple(w))
    rows=frozenset(rows);assert len(rows)==6
    counts=Counter(t for w in rows for t in row_cells[w])
    if all(v<=cap[t]for t,v in counts.items()):domain.append((role,rows))
  assert len(domain)==case['domain_sizes'][str(x)];domains[x]=domain
 def count(points):
  total=0;ordered=sorted(points,key=lambda x:(len(domains[x]),x))
  def dfs(level,used,counts,chosen):
   nonlocal total
   global nodes
   nodes+=1
   if time.monotonic()-started>300:raise TimeoutError('300-second independent join ceiling')
   if level==len(ordered):total+=1;return
   x=ordered[level]
   for role,new in domains[x]:
    if any(w[y]==a and w not in used for w in new for y,a in chosen):continue
    if any(w[x]==role and w not in new for w in used):continue
    union=used|new
    if len(union)>20:continue
    nxt=counts.copy();valid=True
    for w in new-used:
     for t in row_cells[w]:
      nxt[t]+=1
      if nxt[t]>cap[t]:valid=False;break
     if not valid:break
    if valid:dfs(level+1,union,nxt,chosen+[(x,role)])
  dfs(0,frozenset(),Counter(),[]);return total
 assert case['status']=='excluded six-row slice core'
 core=case['core'];assert count(core)==0
 positive=[count([x for x in core if x!=y])for y in core]
 assert positive==case['single_deletion_positive_counts']and all(positive)
 records.append(dict(case=ci,orbit_size=len(orbit),core=core,exact_full_core_joins=0,single_deletion_positive_counts=positive))
 print('PASS case',ci,'core',core,'positive',positive,flush=True)
assert seen==set(product(range(3),repeat=9))and len(seen)==19683
control=[tuple(w)for w in json.loads((D/'inputs/positive-control.json').read_text())['control_rows']]
assert len(control)==21 and set(t for w in control for t in row_cells[w])==set(permutations(range(7),3))
histories=0
for p in permutations(range(7)):
 w=next(w for w in control if all(w[p[r]]==r for r in range(3)))
 for r in range(3):assert w[p[r]]==r;histories+=1
assert histories==15120
result=dict(classes=len(records),raw_tables=len(seen),complete_orbit_partition=True,all_cores_excluded=True,positive_histories=histories,nodes=nodes,seconds_cap=300,records=records)
(D/'results/norm9-independent.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS all 131 classes / 19683 raw tables, exact integer core exclusions, positive deletion controls and 15120 histories',flush=True)
