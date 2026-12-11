"""Exact point-incidence relaxation for one fixed origin. No point symmetries imposed on codes."""
from itertools import product
from functools import lru_cache
from time import monotonic
from pathlib import Path
import json
D=Path(__file__).resolve().parent

def screen(types,counts,i,limit=25000,seconds=1.5):
    js=[j for j in range(3) if j!=i]
    shapes=[(s[js[0]],s[js[1]]) for s in types]
    target=tuple(s[i]*n for s,n in zip(types,counts))
    E=sum(a*b*n*s[i] for (a,b),n,s in zip(shapes,counts,types))-210
    local=[]
    for h in product(*(range(n+1) for n in counts)):
        area=sum(a*b*k for (a,b),k in zip(shapes,h))
        if not 30<=area<=30+E: continue
        if sum(h)+area<37: continue
        # Six possible fixed final points in each direction, five completions each.
        if area+sum(k*a*(b%2) for (a,b),k in zip(shapes,h))<36: continue
        if area+sum(k*b*(a%2) for (a,b),k in zip(shapes,h))<36: continue
        rem = tuple(t-k for t,k in zip(target,h))
        rem_area = sum(k*a*b for k,(a,b) in zip(rem,shapes))
        if rem_area < 180 or sum(rem)+rem_area < 222: continue
        local.append(h)
    # Each local multiplicity has to fit the available total for the seven points.
    nodes=0
    start=monotonic()
    @lru_cache(None)
    def visit(n,remaining):
        nonlocal nodes
        nodes+=1
        if nodes>limit or monotonic()-start>seconds: raise TimeoutError
        if n==0:
            return () if not any(remaining) else None
        area=sum(k*a*b for k,(a,b) in zip(remaining,shapes))
        if area<30*n or sum(remaining)+area<37*n: return None
        for a in local:
            tail=tuple(x-y for x,y in zip(remaining,a))
            if all(0<=t<=(n-1)*b for t,b in zip(tail,counts)):
                rest=visit(n-1,tail)
                if rest is not None: return (a,)+rest
        return None
    try:
        witness=visit(7,target)
        status='slice-count feasible' if witness is not None else 'infeasible'
    except TimeoutError:
        status,witness='capped',None
    return dict(origin=i,target=target,nodes=nodes,patterns=local,status=status,witness=witness)

if __name__=='__main__':
    x=json.loads((D/'profiles.json').read_text())
    v=next(v for v in x['vectors'] if v['passes_slice'] and v['shape']==[0,0,4,15])
    data=[(s,n) for s,n in zip(x['types'],v['counts']) if n]
    types,counts=zip(*data)
    def run(ts,cs,i): return screen(ts,cs,i)
    tests=[run(types,counts,i) for i in (2,0,1)]
    # Broad positive control from the verified cyclic S7 cover.
    pos=run([(3,2,2)],[21],0)
    neg=run([(3,2,2)],[18],1)
    assert pos['status']=='slice-count feasible' and neg['status']=='infeasible'
    result=dict(types=types,counts=counts,tests=tests,positive=pos,negative=neg)
    (D/'slice-results.json').write_text(json.dumps(result,indent=2))
    print([(d['origin'],len(d['patterns']),d['status'],d['nodes']) for d in tests+[pos,neg]])

