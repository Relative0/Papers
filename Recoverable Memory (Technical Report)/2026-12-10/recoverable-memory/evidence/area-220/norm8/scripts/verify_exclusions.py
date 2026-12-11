"""Independent norm-eight-pair joins: integer capacities and exact deficit20."""
from pathlib import Path
from itertools import product,permutations
from collections import Counter,defaultdict
from functools import lru_cache
import json,time,hashlib
D=Path(__file__).resolve().parents[1];catalogs=json.loads((D/'results/catalogs.json').read_text());verified=json.loads((D/'results/catalogs-independent.json').read_text());assert verified['all_used_catalogs_complete']
W=[w for w in product(range(3),repeat=7)if len(set(w))==3];wi={w:i for i,w in enumerate(W)};T=list(permutations(range(7),3));ti={t:i for i,t in enumerate(T)}
C=[tuple(ti[t]for t in product(*[[x for x in range(7)if w[x]==r]for r in range(3)]))for w in W]
@lru_cache(None)
def lifted(x,r,a,b,coords,catid):
 cat=catalogs[catid];out=[]
 for template in cat['options']:
  rows=[]
  for local in template:
   w=[r]*7
   for point,label in zip(coords,local):w[point]=(a,b,r)[label]
   rows.append(wi[tuple(w)])
  rows=frozenset(rows);assert len(rows)==6
  counts=Counter(t for i in rows for t in C[i]);out.append((r,rows,tuple((t,n)for t,n in counts.items()if n>1),sum(12-len(C[i])for i in rows)))
 return out
start=time.monotonic();nodes=0;receipts=[];total_status=Counter();filler_proofs=[]
for passfile in sorted((D/'results').glob('pass-??.json')):
 data=json.loads(passfile.read_text());gi=data['geometry_id'];cases=json.loads((D/'results'/f'cases-{gi:02}.json').read_text());assert len(data['records'])==len(cases['classes'])==data['total_classes']and data['unprocessed_classes']==0
 records=[]
 for case,reference in zip(data['records'],cases['classes']):
  assert case['extras_ids']==reference['extras_ids']and case['orbit_size']==reference['orbit_size']
  status=case['status'];assert status.startswith('excluded'),status
  cap=[1]*210
  for t in reference['extras_ids']:cap[t]+=1
  ex=[T[t]for t in reference['extras_ids']];assert len(ex)==10
  points=case['core']if status in ('excluded slice core','excluded full slice set')else sorted(map(int,case['point_domains']))
  domains={};baseline_empty=[]
  for x in sorted(map(int,case['point_domains'])):
   infos=case['point_domains'][str(x)];assert {v['role']for v in infos}=={0,1,2}and len(infos)==3
   dom=[];baseline_size=0
   for v in infos:
    r=v['role'];a,b=v['axes'];coords=tuple(v['coords']);catid=v['catalog'];cat=catalogs[catid]
    assert sorted((r,a,b))==[0,1,2]and set(coords)==set(range(7))-{x}and len(coords)==6
    expected=[[int(i!=j)for j in range(6)]for i in range(6)]
    for target in ex:
     if target[r]==x:expected[coords.index(target[a])][coords.index(target[b])]+=1
    assert expected==cat['matrix']and cat['status'].startswith('complete')
    # For a zero-excess role q=6 is forbidden by the independently checked area-5 rule.
    for role,rows,overfull,deficit in lifted(x,r,a,b,coords,catid):
     if all(n<=cap[t]for t,n in overfull):
      baseline_size+=1
      if deficit<=20:dom.append((role,rows))
   assert len(dom)==case['domain_sizes'][str(x)];domains[x]=dom;baseline_empty.append(baseline_size==0)
  assert any(not v for v in domains.values())==case['local_sieve_excluded']
  baseline_excluded=any(baseline_empty)
  @lru_cache(None)
  def identity_links(x,y):
   # Only row identities here. Target capacities are checked later with integers.
   table=[set()for v in domains[x]]
   for a in {r for r,u in domains[x]}:
    for b in {r for r,u in domains[y]}:
     lookup=defaultdict(list)
     for j,(r,v)in enumerate(domains[y]):
      if r==b:lookup[frozenset(i for i in v if W[i][x]==a)].append(j)
     for i,(r,u)in enumerate(domains[x]):
      if r==a:table[i].update(lookup.get(frozenset(t for t in u if W[t][y]==b),()))
   return table
  def count(sub,capture=False):
   total=0;found=[]
   def dfs(left,used,counts,choice):
    nonlocal total
    global nodes
    nodes+=1
    if time.monotonic()-start>600:raise TimeoutError('600-second independent exclusion ceiling')
    if not left:
     total+=1
     if capture:found.append((used,counts,choice))
     return
    left=sorted(left,key=lambda item:(len(item[1]),item[0]));x,allowed=left[0]
    for j in sorted(allowed):
     role,new=domains[x][j];union=used|new
     if len(union)>20 or sum(12-len(C[word])for word in union)>20:continue
     nxt=counts.copy();valid=True
     for word in new-used:
      for t in C[word]:
       nxt[t]+=1
       if nxt[t]>cap[t]:valid=False;break
      if not valid:break
     if not valid:continue
     tail=[(y,available&identity_links(x,y)[j])for y,available in left[1:]]
     if all(available for y,available in tail):dfs(tail,union,nxt,choice+[(x,role)])
   dfs([(x,set(range(len(domains[x]))))for x in sub],frozenset(),[0]*210,[]);return total,found
  if status in ('excluded slice core','excluded full slice set'):
   assert count(points)[0]==0
   positive=[]
   if status=='excluded slice core':
    positive=[count([x for x in points if x!=y])[0]for y in points];assert positive==case['single_deletion_positive_counts']and all(positive)
   records.append(dict(class_id=case['class_id'],status='integer core verified',core=points,positive=positive,local_sieve_excluded=case['local_sieve_excluded'],baseline_local_excluded=baseline_excluded))
  else:
   n,joins=count(points,True);assert n==case['full_slice_joins']and n>0
   blocks=[]
   for used,counts,choice in joins:
    rem=[cap[t]-counts[t]for t in range(210)];slots=20-len(used)
    if sum(rem)>12*slots:blocks.append(dict(choices=choice,fixed_word_indices=sorted(used),obstruction='area'));continue
    candidates=[i for i,w in enumerate(W)if all(w[x]!=r for x,r in choice)and all(rem[t]>0 for t in C[i])]
    available={t for i in candidates for t in C[i]};missing=next((t for t in range(210)if rem[t]>0 and t not in available),None)
    assert missing is not None
    blocks.append(dict(choices=choice,fixed_word_indices=sorted(used),obstruction='unfillable target',target_id=missing,target=T[missing],remaining_demand=rem[missing],candidate_rows=len(candidates)))
   records.append(dict(class_id=case['class_id'],status='all full joins blocked independently',joins=n,local_sieve_excluded=case['local_sieve_excluded'],baseline_local_excluded=baseline_excluded))
   filler_proofs.append(dict(geometry_id=gi,class_id=case['class_id'],joins=blocks))
  total_status[status]+=1
 receipt=dict(geometry_id=gi,classes=len(records),baseline_local_excluded=sum(r['baseline_local_excluded']for r in records),baseline_join_pool=sum(not r['baseline_local_excluded']for r in records),local_excluded=sum(r['local_sieve_excluded']for r in records),join_excluded=sum(not r['local_sieve_excluded']for r in records),all_verified=True,records=records);receipts.append(dict(placement_id=gi,classes=len(records),baseline_local_excluded=receipt['baseline_local_excluded'],baseline_join_pool=receipt['baseline_join_pool'],local_excluded=receipt['local_excluded'],join_excluded=receipt['join_excluded'],all_verified=True))
 (D/'results'/f'verified-{gi:02}.json').write_text(json.dumps(receipt,indent=2)+'\n');print('PASS placement',gi,'classes',len(records),flush=True)
control=[tuple(w)for w in json.loads((D/'inputs/positive-control.json').read_text())['control_rows']];assert len(control)==21
assert set(t for w in control for t in C[wi[w]])==set(range(210));histories=0
for p in permutations(range(7)):
 row=next(w for w in control if all(w[p[r]]==r for r in range(3)))
 for r in range(3):assert row[p[r]]==r;histories+=1
assert histories==15120
out=dict(placements=receipts,baseline_local_excluded=sum(r['baseline_local_excluded']for r in receipts),baseline_join_pool=sum(r['baseline_join_pool']for r in receipts),local_excluded=sum(r['local_excluded']for r in receipts),join_excluded=sum(r['join_excluded']for r in receipts),classes=sum(r['classes']for r in receipts),status_counts=dict(total_status),all_excluded=True,independent_nodes=nodes,positive_histories=histories,seconds_cap=600)
assert out['classes']==json.loads((D/'results/enumeration-independent.json').read_text())['total_classes']
(D/'results/filler-obstructions-independent.json').write_text(json.dumps(filler_proofs,indent=2)+'\n')
(D/'results/exclusions-independent.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS all',out['classes'],'classes; ordinary integer exclusions and positive control',histories,flush=True)
