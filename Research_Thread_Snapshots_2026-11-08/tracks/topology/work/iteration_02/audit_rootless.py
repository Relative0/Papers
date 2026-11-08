from audit_search import inspect
from pathlib import Path
from itertools import product
import random,time,json

def rootless(r):
    n=len(r['deleted']); roots=set(); adj=[[] for _ in range(n)]
    for cc in r['columns']:
        if len(cc)==1:roots.add(cc[0][0])
        else:
            (i,a),(j,b)=cc;adj[i].append((j,-a*b));adj[j].append((i,-a*b))
    seen=set()
    for s in range(n):
        if s in seen:continue
        comp=set(); colors={s:1};todo=[s];bad=False
        while todo:
            i=todo.pop();comp.add(i);seen.add(i)
            for j,f in adj[i]:
                if j not in colors:colors[j]=colors[i]*f;todo.append(j)
                elif colors[j]!=colors[i]*f:bad=True
        if bad and not(comp&roots):return comp
    return None

random.seed(45431);start=time.monotonic();badcount=0
for n in range(8,25):
    for trial in range(100000):
        a=n//3;L=range(a);M=range(a,2*a);U=range(2*a,n)
        prob=random.choice([.25,.4,.55,.7])
        ee={(a,b) for a,b in product(L,M) if random.random()<prob}
        ee|={(b,c) for b,c in product(M,U) if random.random()<prob}
        ee|={(a,c) for a,b in tuple(ee) for c in U if (b,c) in ee}
        ll=[random.randrange(4) for _ in range(n)]
        r=inspect(n,ee,ll)
        if r:
            badcount+=1;comp=rootless(r)
            if comp:
                r['rootless_component']=sorted(comp)
                Path(__file__).with_name('audit_rootless_witness.json').write_text(json.dumps(r,indent=2))
                print(json.dumps(r));raise SystemExit
    print(n,badcount,round(time.monotonic()-start,2),flush=True)
print('none')
