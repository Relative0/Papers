"""Independent degree-partition stabilizer and parity-composition coverage."""
from pathlib import Path
from itertools import combinations,permutations,product
from collections import Counter
from math import comb
import json,hashlib
D=Path(__file__).resolve().parents[1];T=list(permutations(range(7),3));ti={t:i for i,t in enumerate(T)};faces=list(combinations(range(7),3));base={tuple(map(int,t))for t in ['012','013','014','015','126','136','146','156']};par=lambda t:sum(t[i]>t[j]for i in range(len(t))for j in range(i+1,len(t)))%2
degree=Counter(x for f in base for x in f);assert degree=={0:4,1:8,2:2,3:2,4:2,5:2,6:4}
# Any support stabilizer preserves these degree classes. Enumerate all of them.
points=[]
for pair,leaves in product(permutations((0,6)),permutations((2,3,4,5))):
 p=[None]*7;p[1]=1;p[0],p[6]=pair
 for x,y in zip((2,3,4,5),leaves):p[x]=y
 transformed={f:0 for f in faces}
 for f in base:
  image=tuple(p[x]for x in f);transformed[tuple(sorted(image))]=-((-1)**par(image))
 assert all(transformed[f]==(-1 if f in base else 0)for f in faces);points.append(tuple(p))
assert len(points)==48;labels=[p for p in permutations(range(3))if par(p)==0];covered_places=set();records=[]
def comp(n):return [(a,b,n-a-b)for a in range(n+1)for b in range(n-a+1)]
for path in sorted((D/'results').glob('cases-??.json')):
 case=json.loads(path.read_text());f=tuple(case['placement']);place_orbit={tuple(sorted(p[x]for x in f))for p in points};assert len(place_orbit)==case['placement_orbit']and not place_orbit&covered_places;covered_places|=place_orbit
 factors=[]
 for face in sorted(base|{f}):
  e=int(face==f);d=int(face in base);even=[ti[t]for t in permutations(face)if par(t)==0];odd=[ti[t]for t in permutations(face)if par(t)==1];options=[]
  for a,b in product(comp(e),comp(e+d)):options.append(tuple(t for ids,mults in [(even,a),(odd,b)]for t,k in zip(ids,mults)for _ in range(k)))
  assert len(options)==len(set(options))==comb(e+2,2)*comb(e+d+2,2);factors.append(options)
 raw={tuple(sorted(t for v in chosen for t in v))for chosen in product(*factors)};assert len(raw)==case['raw_tables']and hashlib.sha256(json.dumps(sorted(raw),separators=(',',':')).encode()).hexdigest()==case['table_set_sha256']
 maps=[]
 for p in points:
  if tuple(sorted(p[x]for x in f))!=f:continue
  for label in labels:
   mapping=[]
   for target in T:
    out=[None]*3
    for r in range(3):out[label[r]]=p[target[r]]
    mapping.append(ti[tuple(out)])
   maps.append(mapping)
 assert len(maps)==case['stabilizer_size']and len(maps)*len(place_orbit)==144
 covered=set()
 for row in case['classes']:
  rep=tuple(row['extras_ids']);assert len(rep)==10 and rep in raw
  orb={tuple(sorted(m[t]for t in rep))for m in maps};assert len(orb)==row['orbit_size']and orb<=raw and not orb&covered;covered|=orb
 assert covered==raw
 records.append(dict(placement_id=case['placement_id'],placement=f,placement_orbit=len(place_orbit),raw_tables=len(raw),orientation_classes=len(case['classes']),complete=True));print('PASS placement',f,len(case['classes']),flush=True)
assert covered_places==set(faces)
out=dict(placements=records,total_classes=sum(r['orientation_classes']for r in records),fixed_support_tables=sum(r['placement_orbit']*r['raw_tables']for r in records),placements_covered=35,group_size=144,complete=True)
(D/'results/enumeration-independent.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS all',out['total_classes'],'classes; full signed-support coverage',out['fixed_support_tables'],flush=True)
