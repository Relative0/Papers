"""Complete norm-ten surplus tables, and an independent composition-based orbit replay."""
from pathlib import Path
from itertools import combinations,permutations,product,combinations_with_replacement
import json,hashlib,sys
D=Path(__file__).resolve().parents[1];F=list(combinations(range(7),3));T=list(permutations(range(7),3));ti={t:i for i,t in enumerate(T)}
par=lambda t:sum(t[i]>t[j]for i in range(len(t))for j in range(i+1,len(t)))%2
verify='--verify'in sys.argv
roots=json.loads((D.parent/'memory220-cocycle-check.json').read_text());reps=[o for o in roots['orbits']if o['norm']==10];assert len(reps)==3
overview=[]
for gi,root in enumerate(reps):
 signed={f:root['representative'].get(''.join(map(str,f)),0)for f in F};group=[]
 for p in permutations(range(7)):
  transformed={f:0 for f in F}
  for f,v in signed.items():
   q=tuple(p[x]for x in f);transformed[tuple(sorted(q))]=v*((-1)**par(q))
  s=next((s for s in (-1,1)if all(transformed[f]==s*signed[f]for f in F)),None)
  if s is not None:
   for r in permutations(range(3)):
    if (-1)**par(r)==s:group.append((p,r))
 factors=[]
 for face,v in signed.items():
  if not v:continue
  ids=[ti[t]for t in permutations(face)if (-1)**par(t)==(1 if v>0 else -1)]
  if verify:
   n=abs(v);options=[tuple(t for t,k in zip(ids,(a,b,n-a-b))for _ in range(k))for a in range(n+1)for b in range(n-a+1)]
  else:options=list(combinations_with_replacement(ids,abs(v)))
  factors.append(options)
 raw={tuple(sorted(t for block in blocks for t in block))for blocks in product(*factors)}
 assert all(len(row)==10 for row in raw)
 maps=[]
 for p,r in group:
  if verify:
   mapping=[]
   for t in T:
    out=[None]*3
    for i in range(3):out[r[i]]=p[t[i]]
    mapping.append(ti[tuple(out)])
   maps.append(tuple(mapping))
  else:maps.append(tuple(ti[tuple(p[t[r[i]]]for i in range(3))]for t in T))
 path=D/'results'/f'cases-{gi:02}.json'
 if verify:
  saved=json.loads(path.read_text());classes=saved['classes'];covered=set()
  for case in classes:
   rep=tuple(case['extras_ids']);assert rep in raw
   orbit={tuple(sorted(m[t]for t in rep))for m in maps};assert len(orbit)==case['orbit_size']and orbit<=raw and not orbit&covered;covered|=orbit
  assert covered==raw
  assert saved['table_set_sha256']==hashlib.sha256(json.dumps(sorted(raw),separators=(',',':')).encode()).hexdigest()
 else:
  left=set(raw);classes=[]
  while left:
   rep=min(left);orbit={tuple(sorted(m[t]for t in rep))for m in maps};assert orbit<=left;left-=orbit;classes.append(dict(extras_ids=rep,orbit_size=len(orbit)))
  path.write_text(json.dumps(dict(placement_id=gi,placement=root['representative'],stabilizer_size=len(group),raw_tables=len(raw),orientation_classes=len(classes),table_set_sha256=hashlib.sha256(json.dumps(sorted(raw),separators=(',',':')).encode()).hexdigest(),classes=classes),indent=2)+'\n')
 overview.append(dict(placement_id=gi,placement=root['representative'],orientation_classes=len(classes),raw_tables=len(raw),stabilizer_size=len(group),complete=True));print(gi,'raw',len(raw),'group',len(group),'classes',len(classes),flush=True)
out=dict(placements=overview,total_classes=sum(o['orientation_classes']for o in overview),complete=True,scope='All three norm-ten signed-cocycle orbits; extra incidence exactly equals signed L1 norm, so no parity-cancelling pair is available.')
(D/'results'/('enumeration-independent.json'if verify else'enumeration.json')).write_text(json.dumps(out,indent=2)+'\n')
