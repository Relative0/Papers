"""Independent weak-composition table generation and explicit label-map action."""
from pathlib import Path
from itertools import permutations,product,combinations,combinations_with_replacement
from collections import Counter
from math import comb
import hashlib,json
D=Path(__file__).resolve().parents[1];T=list(permutations(range(7),3));ti={t:i for i,t in enumerate(T)};faces=list(combinations(range(7),3));star={t for t in faces if 0 in t and 1 in t}
par=lambda t:sum(t[i]>t[j]for i in range(len(t))for j in range(i+1,len(t)))%2
points=[p for p in permutations(range(7))if set(p[:2])=={0,1}];assert len(points)==240
roles=list(permutations(range(3)));covered_geometries=set();receipts=[]
def comp(n):return [(a,b,n-a-b)for a in range(n+1)for b in range(n-a+1)]
for pth in sorted((D/'results').glob('cases-??.json')):
 case=json.loads(pth.read_text());g=tuple(map(tuple,case['triangles']));e=Counter(g)
 geo_orbit={tuple(sorted(tuple(sorted(p[x]for x in t))for t in g))for p in points};assert not geo_orbit&covered_geometries;covered_geometries|=geo_orbit
 assert len(geo_orbit)==case['geometry_orbit_size']
 factors=[]
 for face in sorted(star|set(g)):
  even=[ti[t]for t in permutations(face)if par(t)==0];odd=[ti[t]for t in permutations(face)if par(t)==1];options=[]
  for a,b in product(comp(e[face]+int(face in star)),comp(e[face])):
   options.append(tuple(t for ids,mults in [(even,a),(odd,b)]for t,k in zip(ids,mults)for _ in range(k)))
  assert len(options)==len(set(options))==comb(e[face]+int(face in star)+2,2)*comb(e[face]+2,2);factors.append(options)
 raw={tuple(sorted(t for factor in factors_chosen for t in factor))for factors_chosen in product(*factors)}
 assert len(raw)==case['raw_tables']and hashlib.sha256(json.dumps(sorted(raw),separators=(',',':')).encode()).hexdigest()==case['table_set_sha256']
 maps=[]
 for p in points:
  if tuple(sorted(tuple(sorted(p[x]for x in t))for t in g))!=g:continue
  for label in roles:
   if par(label)!=int(p[0]==1):continue
   mapping=[]
   for target in T:
    out=[None]*3
    for r in range(3):out[label[r]]=p[target[r]]
    mapping.append(ti[tuple(out)])
   maps.append(mapping)
 assert len(maps)==case['stabilizer_size']and len(maps)*len(geo_orbit)==720
 covered=set()
 for row in case['classes']:
  rep=tuple(row['extras_ids']);assert rep in raw
  orbit={tuple(sorted(m[t]for t in rep))for m in maps};assert len(orbit)==row['orbit_size']and orbit<=raw and not orbit&covered;covered|=orbit
 assert covered==raw
 receipts.append(dict(geometry_id=case['geometry_id'],geometry_orbit=len(geo_orbit),raw_tables=len(raw),orientation_classes=len(case['classes']),complete=True))
 print('PASS geometry',case['geometry_id'],len(raw),len(case['classes']),flush=True)
assert covered_geometries==set(combinations_with_replacement(faces,2))and len(covered_geometries)==630
out=dict(geometries=receipts,total_classes=sum(r['orientation_classes']for r in receipts),fixed_star_tables=sum(r['geometry_orbit']*r['raw_tables']for r in receipts),geometry_multisets=630,complete=True)
assert out['total_classes']==json.loads((D/'results/enumeration.json').read_text())['total_classes']
(D/'results/enumeration-independent.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS complete coverage',out['total_classes'],out['fixed_star_tables'],flush=True)
