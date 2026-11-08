"""Exact adaptive acquisition; no external solver or physical acquisition."""
from functools import lru_cache
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import random, json
INF = float('inf')

def solve(sensors, target, costs, prior, available=lambda h,j:True):
    n,m=len(target),len(sensors)
    assert sum(prior)==1 and all(p>=0 for p in prior) and all(c>=0 for c in costs)
    @lru_cache(None)
    def dp(h):
        B=tuple(x for x in range(n) if all(v<0 or sensors[j][x]==v for j,v in enumerate(h)))
        if not B or len({target[x] for x in B})<=1:return Q(0),Q(0)
        options=[]
        for j in range(m):
            if h[j]>=0 or not available(h,j):continue
            children=[]
            for v in (0,1):
                if any(sensors[j][x]==v for x in B):
                    hh=list(h);hh[j]=v;children.append(dp(tuple(hh)))
            if any(w==INF for w,e in children):continue
            options.append((costs[j]+max(w for w,e in children),
                            sum(prior[x] for x in B)*costs[j]+sum(e for w,e in children)))
        return (min(w for w,e in options),min(e for w,e in options)) if options else (INF,INF)
    return dp((-1,)*m),dp

def enumerate_vectors(sensors,target,costs,available=lambda h,j:True):
    # Enumerate all attainable per-state path-cost vectors, with NO objective pruning.
    n,m=len(target),len(sensors)
    def rec(B,h):
        if len({target[x] for x in B})<=1:return {(Q(0),)*len(B)}
        output=set()
        for j in range(m):
            if h[j]>=0 or not available(h,j):continue
            groups=[tuple(x for x in B if sensors[j][x]==v) for v in (0,1)]
            choices=[]
            for v,g in enumerate(groups):
                hh=list(h);hh[j]=v
                choices.append(rec(g,tuple(hh)) if g else {()})
            for left,right in product(*choices):
                vals=dict(zip(groups[0],left));vals.update(zip(groups[1],right))
                output.add(tuple(costs[j]+vals[x] for x in B))
        return output
    return rec(tuple(range(n)),(-1,)*m)

def static(sensors,target,costs):
    best=INF
    for mask in range(1<<len(sensors)):
        values={};ok=True
        for x,f in enumerate(target):
            sig=tuple(s[x] for j,s in enumerate(sensors) if mask>>j&1)
            if sig in values and values[sig]!=f:ok=False;break
            values[sig]=f
        if ok:best=min(best,sum(c for j,c in enumerate(costs) if mask>>j&1))
    return best

def check(s,t,c,p,avail=lambda h,j:True):
    actual,_=solve(s,t,c,p,avail)
    vectors=enumerate_vectors(s,t,c,avail)
    expected=(min(max(v) for v in vectors),min(sum(a*b for a,b in zip(p,v)) for v in vectors)) if vectors else (INF,INF)
    assert actual==expected,(actual,expected)
    # Plain Boolean baseline: relabel the required truth output by fixed NOT.
    if set(t)<={0,1}:assert solve(s,tuple(1-v for v in t),c,p,avail)[0]==actual
    return actual

def main():
    rng=random.Random(20261104)
    for _ in range(300):
        n,m=rng.randrange(1,5),rng.randrange(0,4)
        s=tuple(tuple(rng.randrange(2) for _ in range(n)) for _ in range(m))
        t=tuple(rng.randrange(2) for _ in range(n));c=tuple(Q(rng.randrange(4)) for _ in range(m))
        weights=[rng.randrange(4) for _ in range(n)]
        if not sum(weights):weights[0]=1
        p=tuple(Q(w,sum(weights)) for w in weights)
        check(s,t,c,p)
    family=[]
    for b in (1,2):
        k=2**b;states=list(product((0,1),repeat=b+k))
        s=tuple(tuple(x[j] for x in states) for j in range(b+k))
        # Direct indexing and explicit plain Boolean multiplexer must agree.
        t=tuple(x[b+sum(x[j]<<j for j in range(b))] for x in states)
        boolean=tuple(int(any(all(x[j]==((i>>j)&1) for j in range(b)) and x[b+i] for i in range(k))) for x in states)
        assert boolean==t
        c=(Q(1),)*(b+k);p=(Q(1,len(states)),)*len(states)
        optimum,_=solve(s,t,c,p)
        assert optimum[0]==b+1 and optimum[1]<=b+1
        fixed=static(s,t,c);assert fixed==b+k
        assert solve(s,boolean,c,p)[0]==optimum
        family.append({'b':b,'k':k,'states':len(states),'worst':str(optimum[0]),'expected_uniform':str(optimum[1]),'nonadaptive_and_installed':str(fixed)})
    # One history-dependent constraint: t (index1) requires observed g=1.
    gate=lambda h,j:j!=1 or h[0]==1
    s=((0,0,1,1),(0,1,0,1));t=s[1];c=(Q(0),Q(1));p=(Q(0),Q(0),Q(1,2),Q(1,2))
    assert static(s,t,c)==1
    impossible=check(s,t,c,p,gate);assert impossible==(INF,INF)
    # Constant-result zero-cost test is REQUIRED to unlock t; it must not be pruned.
    s2=((1,1),(0,1));t2=(0,1);p2=(Q(1),Q(0))
    unlocked,dp=solve(s2,t2,c,p2,gate)
    assert unlocked==(1,1) and dp((0,-1))==(0,0) # impossible history
    assert check(s2,t2,c,p2,gate)==unlocked
    # Same feasible B but different histories can have different legal tests.
    assert gate((-1,-1),1)==False and gate((1,-1),1)==True
    # Expected and worst objectives can require different policies.
    differing=None
    for _ in range(1000):
        n=4;m=3
        ss=tuple(tuple(rng.randrange(2) for _ in range(n)) for _ in range(m))
        tt=(0,1,0,1);cc=tuple(Q(rng.randrange(1,5)) for _ in range(m));pp=(Q(7,10),Q(1,10),Q(1,10),Q(1,10))
        vectors=enumerate_vectors(ss,tt,cc)
        if not vectors:continue
        w=min(map(max,vectors));e=min(sum(a*b for a,b in zip(pp,v)) for v in vectors)
        if not any(max(v)==w and sum(a*b for a,b in zip(pp,v))==e for v in vectors):
            check(ss,tt,cc,pp)
            differing={'sensors':ss,'target':tt,'costs':list(map(str,cc)),'prior':list(map(str,pp)),'worst_optimum':str(w),'expected_optimum':str(e),'attaining_both':False};break
    assert differing
    out={'status':'PASS','independent_tree_vector_cases':300,'address_family':family,
         'availability':{'static_cover_cost':1,'adaptive_exact':'impossible even though impossible branch has zero prior mass','constant_unlock_cost':1,'unreachable_history_ignored':True},
         'different_objectives':differing,'baseline':'Same sensors/costs/prior and direct Boolean target; exact equality, no CM speedup claimed.'}
    Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
