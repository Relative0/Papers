"""Independent exhaustive Bellman calculation for the parent relaxation."""
from functools import lru_cache
from itertools import permutations
from fractions import Fraction as F
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parent
S=(3,4,6,7) # 011,100,110,111
L={3:0,4:0,6:1,7:1}
ORDERS=tuple(permutations(range(3)))

def state(h,mask):
    return tuple(0 if mask & (1<<j) else (h >> (2-j)) & 1 for j in range(3))

def port(h,mask,j):
    a,b,c=state(h,mask)
    return (1-a)*(1-b) if j==0 else 1-b*c

def split(group,mask,j):
    return tuple(tuple(h for h in group if port(h,mask,j)==z) for z in range(2)
                 if any(port(h,mask,j)==z for h in group))

def mono(group): return len({L[h] for h in group})<=1
def healthy(group,mask): return all(state(h,mask)==(0,0,0) for h in group)

@lru_cache(None)
def optimum(group,mask,remaining=None):
    """Exact report and restoration, all actions priced one, uniform posterior."""
    if mono(group) and healthy(group,mask): return F(0)
    values=[]
    if remaining is None:
        repairs=tuple(j for j in range(3) if not mask & (1<<j))
    else:
        # May advance to a later position only if every skipped component
        # is certainly healthy. This permits adaptive skipping at no cost.
        repairs=[]
        for k,j in enumerate(remaining):
            if all(all(state(h,mask)[earlier]==0 for h in group) for earlier in remaining[:k]):
                repairs.append(j)
        repairs=tuple(repairs)
    for j in repairs:
        if all(state(h,mask)[j]==0 for h in group):
            continue # Silent known-identity repair cannot improve any policy.
        nextrem=None if remaining is None else remaining[remaining.index(j)+1:]
        child=optimum(group,mask|(1<<j),nextrem)
        if child is not None: values.append(1+child)
    for j in range(2):
        blocks=split(group,mask,j)
        if len(blocks)==1: continue # A deterministic uninformative read is removable.
        children=[optimum(b,mask,remaining) for b in blocks]
        if all(v is not None for v in children):
            values.append(1+sum(F(len(b),len(group))*v for b,v in zip(blocks,children)))
    return min(values) if values else None

def fixed_error(order):
    masks=[0]
    for j in order: masks.append(masks[-1]|(1<<j))
    groups={}
    for h in S:
        sig=tuple((port(h,m,0),port(h,m,1)) for m in masks)
        groups.setdefault(sig,[]).append(h)
    errors=sum(min(sum(L[h]==0 for h in g),sum(L[h]==1 for h in g)) for g in groups.values())
    return F(errors,len(S)),tuple(tuple(g) for g in groups.values())

adaptive=optimum(S,0)
assert adaptive==4
fixed=[]
for order in ORDERS:
    cost=optimum(S,0,order)
    error,groups=fixed_error(order)
    assert cost is None
    assert error==F(1,4)
    fixed.append({'order':''.join('ABC'[j] for j in order),'exact_cost':None,
                  'optimal_error_with_unrestricted_cost':str(error),'signature_fibers':groups})

result={'adaptive_exact_restoration_optimal_expected_unit_cost':str(adaptive),
        'fixed_orders':fixed,'bellman_states':optimum.cache_info().currsize,
        'method':'All informative probes and not-yet-effective local resets; adaptive safe skipping in fixed order allowed.'}
(ROOT/'relaxation_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
