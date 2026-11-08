from audit_search import inspect
from pathlib import Path
import json
from itertools import combinations
p=Path(__file__).with_name('audit_witness.json')
r=json.loads(p.read_text()); n=r['n']; labels=r['labels']; edges=set(map(tuple,r['edges']))
chosen=None
for k in range(3,n+1):
    for vv in combinations(range(n),k):
        ix={v:i for i,v in enumerate(vv)}
        ee={(ix[a],ix[b]) for a,b in edges if a in ix and b in ix}
        ll=[labels[x] for x in vv]
        rr=inspect(k,ee,ll)
        if rr:
            chosen=rr;break
    if chosen:break
print('vertices',chosen)
edges=set(map(tuple,chosen['edges']));labels=chosen['labels'];n=chosen['n']
def closure(ee):
    ee=set(ee)
    while True:
        added={(a,d) for a,b in ee for c,d in ee if b==c}
        if added<=ee:return ee
        ee|=added
while True:
    covers={e for e in edges if not any((e[0],j) in edges and (j,e[1]) in edges for j in range(n))}
    for e in sorted(covers):
        e2=closure(covers-{e})
        rr=inspect(n,e2,labels)
        if rr:edges=e2;chosen=rr;break
    else:break
chosen['covers']=sorted(e for e in edges if not any((e[0],j) in edges and (j,e[1]) in edges for j in range(n)))
Path(__file__).with_name('audit_minimal_witness.json').write_text(json.dumps(chosen,indent=2))
print(json.dumps(chosen))
