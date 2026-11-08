"""Exact iteration-03 checks; Python stdlib; writes only adjacent checks.json."""
from itertools import product,combinations
from functools import lru_cache
from pathlib import Path
import json

W=tuple(product(range(2),repeat=3))
F=tuple(u if a==0 else v for a,u,v in W)
Q=(tuple(w[0] for w in W),tuple(w[1] for w in W),tuple(w[2] for w in W),(0,)*8)

def monochrome(S): return len({F[i] for i in S})<=1
def children(S,q): return tuple(tuple(i for i in S if Q[q][i]==y) for y in (0,1) if any(Q[q][i]==y for i in S))
def fixed_ok(S,ports):
    cells={}
    for i in S: cells.setdefault(tuple(Q[q][i] for q in ports),set()).add(F[i])
    return all(len(c)==1 for c in cells.values())
def cover_ok(S,ports):
    return all(F[i]==F[j] or any(Q[q][i]!=Q[q][j] for q in ports) for i,j in combinations(S,2))

@lru_cache(None)
def possible(S,ports,bits,rounds):
    if monochrome(S): return True
    if bits<7 or rounds<8: return False
    return any(all(possible(T,tuple(p for p in ports if p!=q),bits-7,rounds-8)
                   for T in children(S,q)) for q in ports)

# Independent explicit tree construction, without the resource recurrence.
@lru_cache(None)
def trees(S,ports,depth):
    if monochrome(S): return (('leaf',F[S[0]] if S else 0),)
    if depth==0: return ()
    ans=[]
    for q in ports:
        sub=children(S,q)
        options=[trees(T,tuple(p for p in ports if p!=q),depth-1) for T in sub]
        for branches in product(*options): ans.append(('query',q,branches))
    return tuple(ans)

def main():
    paths=[]
    for a,u,v in W:
        base=[0,0,1,3,3] if a==0 else [3,3,1,0,0]
        p=[s+4*u+8*v for s in base]
        p.append(p[-1]&~4);p.append(p[-1]&~8)
        p.append(p[-1]&~1);p.append(p[-1]&~2)
        assert all((x^y).bit_count()<=1 for x,y in zip(p,p[1:]))
        assert p[-1]==0
        dp,dq=((1,-1) if a==0 else (-1,1))
        assert p[2-dp]&3==0 and p[2-dq]&3==3
        assert 0<=3-(2-dp)<=2 and 0<=3-(2-dq)<=2
        assert ((p[0]>>2)&1)==u and ((p[0]>>3)&1)==v
        paths.append(dict(a=a,u=u,v=v,target=u if a==0 else v,offsets=[dp,dq],body_path=p))
    S=tuple(range(8));ports=(0,1,2,3)
    subsets=[p for k in range(5) for p in combinations(ports,k)]
    fixed=[p for p in subsets if fixed_ok(S,p)]
    assert fixed==[(0,1,2),(0,1,2,3)]
    assert possible(S,ports,14,16) and not possible(S,ports,13,16) and not possible(S,ports,14,15)
    assert not possible(S,(0,3),100,100)
    # Explicit adversarial pairs for every fixed pair or singleton selection.
    obstructions=[]
    for p in subsets:
        if len(p)<=2:
            i,j=next((i,j) for i,j in combinations(S,2) if F[i]!=F[j] and all(Q[q][i]==Q[q][j] for q in p))
            obstructions.append(dict(ports=p,histories=[W[i],W[j]],targets=[F[i],F[j]]))
    # All subsets of W and all port subsets: pair cover iff partition criterion.
    cover_cases=0
    for mask in range(256):
        V=tuple(i for i in S if mask>>i&1)
        for p in subsets:
            assert cover_ok(V,p)==fixed_ok(V,p);cover_cases+=1
    # All nonempty version spaces, all depth bounds 0..3: tree oracle vs resource DP.
    tree_cases=0
    for mask in range(1,256):
        V=tuple(i for i in S if mask>>i&1)
        for d in range(4):
            assert bool(trees(V,ports,d))==possible(V,ports,7*d,8*d);tree_cases+=1
    # Clock/current indistinguishability certificate.
    pair_i=W.index((0,0,0));pair_j=W.index((0,1,0))
    assert F[pair_i]!=F[pair_j] and all(Q[q][pair_i]==Q[q][pair_j] for q in (0,3))
    # Attaining adaptive policy and exact request/response transaction schedule.
    policy=[]
    for i,(a,u,v) in enumerate(W):
        chosen=(0,1 if a==0 else 2)
        assert Q[chosen[1]][i]==F[i]
        schedule=[dict(port=q,request=[8*t,8*t+4],compute=[8*t+4,8*t+5],response=[8*t+5,8*t+8]) for t,q in enumerate(chosen)]
        policy.append(dict(history=W[i],ports=chosen,answer=F[i],bits=14,rounds=16,schedule=schedule))
    result=dict(histories=paths,port_names=['clock_A','archive_U0','archive_V0','fresh_zero'],
        fixed_identifying_sets=fixed,fixed_optimum=dict(bits=21,rounds=24),
        adaptive_optimum=dict(bits=14,rounds=16),pair_cover_cases=cover_cases,tree_oracle_cases=tree_cases,
        fixed_obstruction_certificates=obstructions,adaptive_policy=policy,
        clock_only_impossibility_pair=[W[pair_i],W[pair_j]],assumptions='serialized RPC; 4-bit request, 1 compute round, 3-bit response; current body remains zero')
    Path(__file__).with_name('checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['fixed_optimum','adaptive_optimum','pair_cover_cases','tree_oracle_cases']},indent=2))
    print('All exact checks passed.')

if __name__=='__main__': main()
