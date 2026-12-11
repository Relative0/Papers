"""Complete point-orbit classification of four triangle occurrences covering 7."""
from pathlib import Path
import json,itertools
from collections import Counter
D=Path(__file__).resolve().parents[1];faces=list(itertools.combinations(range(7),3));index={t:i for i,t in enumerate(faces)}
perms=list(itertools.permutations(range(7)));maps=[[index[tuple(sorted(p[x]for x in t))]for t in faces]for p in perms]
raw={g for g in itertools.combinations_with_replacement(range(35),4)if len(set().union(*(faces[i]for i in g)))==7}
unseen=set(raw);out=[]
while unseen:
 g=min(unseen);orbit={tuple(sorted(mp[i]for i in g))for mp in maps};assert orbit<=unseen;unseen-=orbit
 stabilizer=[p for p,mp in zip(perms,maps)if tuple(sorted(mp[i]for i in g))==g];tri=[faces[i]for i in g];deg=Counter(x for t in tri for x in t)
 out.append(dict(triangles=tri,orbit_size=len(orbit),point_stabilizer=stabilizer,degrees=[deg[x]for x in range(7)],leaves=[x for x in range(7)if deg[x]==1]))
assert sum(x['orbit_size']for x in out)==len(raw)
result=dict(raw_triangle_multisets=len(raw),classes=len(out),geometries=out)
(D/'results/memory-geometries.json').write_text(json.dumps(result,indent=2)+'\n');print('raw',len(raw),'classes',len(out),'leaf histogram',dict(Counter(len(x['leaves'])for x in out)))
for j,x in enumerate(out):print(j,x['triangles'],'leaves',x['leaves'],'group',len(x['point_stabilizer']))
