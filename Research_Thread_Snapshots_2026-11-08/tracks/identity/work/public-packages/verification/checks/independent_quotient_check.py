"""Independent exact reviewer checks. Standard library, no external writes."""
from itertools import product
from pathlib import Path
import json

def comp(f,g): return tuple(f[g[x]] for x in range(len(f)))

def partitions(n):
    return [p for p in product(range(n),repeat=n)
            if p[0]==0 and all(p[i]<=1+max(p[:i]) for i in range(1,n))]

def decoded(r,f):
    k=max(r)+1
    return any(all(d[r[f[x]]]==r[x] for x in range(len(r)))
               for d in product(range(k),repeat=k))

def invariant(r,S):
    n=len(r)
    return all(r[x]!=r[y] or r[f[x]]==r[f[y]]
               for f in S for x in range(n) for y in range(n))

def closure(n,S,e):
    rel={(x,x) for x in range(n)} | {(x,e[x]) for x in range(n)}
    while True:
        new=rel | {(y,x) for x,y in rel}
        new |= {(x,z) for x,y in rel for yy,z in rel if y==yy}
        new |= {(f[x],f[y]) for f in S for x,y in rel}
        if new==rel: return rel
        rel=new

def verify(S):
    n=len(next(iter(S)))
    minrank=min(len(set(f)) for f in S)
    candidates=[f for f in S if len(set(f))==minrank and comp(f,f)==f]
    assert candidates
    rel=closure(n,S,candidates[0])
    assert all(closure(n,S,e)==rel for e in candidates)
    count=0
    for r in partitions(n):
        brute=all(decoded(r,f) for f in S)
        structural=invariant(r,S) and all(r[x]==r[y] for x,y in rel)
        assert brute==structural,(S,r)
        count+=1
    return count,rel

def generated(n,gens):
    S={tuple(range(n)),*gens}
    while True:
        new=S|{comp(f,g) for f in S for g in S}
        if new==S:return S
        S=new

out={}
seen=set(); cases=0
maps=list(product(range(3),repeat=3))
for f,g in product(maps,repeat=2):
    S=generated(3,[f,g]); key=frozenset(S)
    if key in seen:continue
    seen.add(key); cnt,_=verify(S);cases+=cnt
out['distinct_monoids_generated_by_at_most_two_maps_n3']=len(seen)
out['partition_comparisons_for_these_monoids']=cases

machines=0;mcases=0
for n in (1,2,3):
    fs=list(product(range(n),repeat=n))
    for T in fs:
        for b in product(range(2),repeat=n):
            S={f for f in fs if comp(T,f)==comp(f,T) and
               all(b[f[x]]==b[x] for x in range(n))}
            count,_=verify(S);machines+=1;mcases+=count
out['all_unary_binary_output_machines_n1_to_n3']=machines
out['machine_partition_comparisons']=mcases

for name,T in [('three_state_tail',(1,0,0)),('two_two_cycles',(1,0,3,2))]:
    n=len(T)
    S={f for f in product(range(n),repeat=n) if comp(T,f)==comp(f,T)}
    _,rel=verify(S)
    out[name]={'endomorphisms':sorted(S),'units':[f for f in sorted(S) if len(set(f))==n],
               'min_rank':min(len(set(f)) for f in S),'rho_pairs':sorted(rel),
               'robust_partitions':[r for r in partitions(n) if all(decoded(r,f) for f in S)]}
out['status']='PASS'
ts=((0,0,0),(1,1,1))
S={f for f in product(range(3),repeat=3) if all(comp(T,f)==comp(f,T) for T in ts)}
_,rel=verify(S)
assert len(S)==3 and min(len(set(f)) for f in S)==2 and len(rel)==9
out['three_state_two_constants_rank_gap']={'endomorphisms':sorted(S),'min_rank':2,'rho_pairs':sorted(rel)}
T=(1,2,2);b=(0,0,1)
S={f for f in product(range(3),repeat=3) if comp(T,f)==comp(f,T) and all(b[f[x]]==b[x] for x in range(3))}
assert S=={(0,1,2)} and decoded(b,(0,1,2)) and not invariant(b,{T})
out['robust_partition_not_task_congruence']={'T':T,'b':b,'r':b,'endomorphisms':sorted(S)}
Path(__file__).with_name('reviewer_checks.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2))
