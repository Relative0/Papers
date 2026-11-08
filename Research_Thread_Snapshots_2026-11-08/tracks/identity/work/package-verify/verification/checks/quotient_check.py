"""Exact, bounded iteration-02 checks. Python standard library; CPU; no Git/network.
Writes results.json only alongside this script. Functions use left composition.
"""
from itertools import product, combinations
from functools import lru_cache
from pathlib import Path
from collections import Counter
import hashlib, json, time, platform

def compose(f,g): return tuple(f[g[x]] for x in range(len(f)))
def canonical(values):
    names={}
    return tuple(names.setdefault(v,len(names)) for v in values)
@lru_cache(None)
def partitions(n):
    return tuple(p for p in product(range(n),repeat=n)
                 if p[0]==0 and all(p[i]<=max(p[:i])+1 for i in range(1,n)))
@lru_cache(None)
def maps(n): return tuple(product(range(n),repeat=n))
def decoder_exists(r,after):
    d={}
    for old,new in zip(r,after):
        if new in d and d[new]!=old:return False
        d[new]=old
    return True
def invariant(r,S):
    return all(r[i]!=r[j] or r[f[i]]==r[f[j]]
               for f in S for i,j in combinations(range(len(r)),2))
def contains(r,rho):
    return all(rho[i]!=rho[j] or r[i]==r[j]
               for i,j in combinations(range(len(r)),2))
def closure(n,S,pairs):
    parent=list(range(n))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    def union(i,j):
        i,j=root(i),root(j)
        if i==j:return False
        parent[j]=i;return True
    for i,j in pairs:union(i,j)
    change=True
    while change:
        change=False
        for f in S:
            for i,j in combinations(range(n),2):
                if root(i)==root(j):change=union(f[i],f[j]) or change
    return canonical(tuple(root(i) for i in range(n)))
def endomorphisms(ts,b):
    return tuple(f for f in maps(len(b)) if all(b[f[x]]==b[x] for x in range(len(b)))
                 and all(compose(f,t)==compose(t,f) for t in ts))
def predictive(ts,b):
    r=canonical(b)
    while True:
        new=canonical(tuple((r[x],)+tuple(r[t[x]] for t in ts) for x in range(len(b))))
        if new==r:return r
        r=new

@lru_cache(None)
def analyze(S):
    n=len(S[0]); rank=min(len(set(f)) for f in S)
    idem=[f for f in S if compose(f,f)==f]
    mins=[e for e in idem if len(set(e))==rank]
    assert mins
    rho=closure(n,S,[(x,mins[0][x]) for x in range(n)])
    for e in mins:
        assert closure(n,S,[(x,e[x]) for x in range(n)])==rho
        for s in S:
            ese=compose(e,compose(s,e))
            assert len(set(ese))==rank
            assert {ese[x] for x in set(e)}==set(e)
    all_idem=closure(n,S,[(x,e[x]) for e in idem for x in range(n)])
    assert all_idem==rho
    robust=[]
    for r in partitions(n):
        # Direct criterion: solve decoder consistency for every replacement.
        direct=all(decoder_exists(r,tuple(r[f[x]] for x in range(n))) for f in S)
        # Structural criterion: invariant coarsening of the constructed quotient.
        structural=contains(r,rho) and invariant(r,S)
        assert direct==structural
        # Independent full bijection criterion on memory values.
        permutations=True
        for f in S:
            image={}
            for x in range(n):
                if r[x] in image and image[r[x]]!=r[f[x]]:permutations=False
                image[r[x]]=r[f[x]]
            if len(set(image.values()))!=len(set(r)):permutations=False
        assert direct==permutations
        if direct:robust.append(r)
    # Meet of every directly robust partition is independently the finest one.
    meet=canonical(tuple(tuple(r[x] for r in robust) for x in range(n)))
    assert meet==rho
    assert len(set(rho))<=rank
    return rho,tuple(robust),rank,len(mins)

def describe(ts,b):
    S=endomorphisms(ts,b);rho,robust,rank,mi=analyze(S)
    blocks=sorted(set(rho)); reps=[rho.index(q) for q in blocks]
    induced=sorted({tuple(rho[f[x]] for x in reps) for f in S})
    return dict(transitions=ts,output=b,endomorphisms=S,
                automorphisms=[f for f in S if len(set(f))==len(b)],
                predictive=predictive(ts,b),rho=rho,robust_partitions=robust,
                minimum_rank=rank,minimum_rank_idempotents=mi,quotient_group=induced)

def exhaustive():
    totals=Counter();per_range=[]; minima={}
    for actions,max_n in [(1,4),(2,3)]:
        for n in range(1,max_n+1):
            c=Counter()
            for ts in product(maps(n),repeat=actions):
                for b in product(range(2),repeat=n):
                    S=endomorphisms(ts,b);rho,robust,rank,_=analyze(S)
                    E=predictive(ts,b)
                    assert contains(E,rho) # rho subset E
                    assert all(rho[x]!=rho[y] or rho[t[x]]==rho[t[y]]
                               for t in ts for x,y in combinations(range(n),2))
                    assert all(decoder_exists(E,tuple(E[f[x]] for x in range(n))) for f in S)
                    c['machines']+=1;c['memory_partition_cases']+=len(partitions(n))
                    c['robust_partitions']+=len(robust)
                    hidden=any(E[x]==E[y] and rho[x]!=rho[y]
                               for x,y in combinations(range(n),2))
                    irreversible=rank<n
                    if hidden:c['hidden_memory_machines']+=1
                    if hidden and irreversible:c['irreversible_hidden_memory_machines']+=1
                    if len(set(rho))<rank:c['strict_rank_bound_machines']+=1
                    for label,condition in [('hidden',hidden),('irreversible_hidden',hidden and irreversible),
                                            ('strict_rank',len(set(rho))<rank)]:
                        if condition and (label not in minima or n<minima[label]['n']):
                            minima[label]={'n':n,'actions':actions,'transitions':ts,'output':b}
            per_range.append(dict(actions=actions,n=n,**c));totals.update(c)
    return dict(totals=dict(totals),ranges=per_range,first_smallest_examples=minima,
                distinct_endomorphism_monoids=analyze.cache_info().currsize)

def special_cases():
    swap=describe(((1,0),),(0,0))
    tail=describe(((1,0,0),),(0,0,0))
    double=describe(((1,0,3,2),),(0,0,0,0))
    nonblock=describe(((1,2,3,0),),(0,0,0,0))
    strict3=describe(((0,0,0),(1,1,1)),(0,0,0))
    nontask=describe(((1,2,2),),(0,0,1))
    assert swap['rho']==(0,1)
    assert tail['rho']==(0,1,1) and len(tail['endomorphisms'])==3
    assert len(tail['automorphisms'])==1 and len(tail['quotient_group'])==2
    assert double['minimum_rank']==2 and double['rho']==(0,0,0,0)
    assert (0,1,0,1) in nonblock['robust_partitions']
    assert (0,0,1,1) not in nonblock['robust_partitions']
    assert strict3['minimum_rank']==2 and strict3['rho']==(0,0,0)
    assert len(nontask['endomorphisms'])==1
    assert (0,0,1) in nontask['robust_partitions']
    assert not invariant((0,0,1),((1,2,2),))
    # Constant prose report cannot detect memory erasure or a copy's lineage.
    H=list(product(range(2),repeat=2));report=['I remember my origin']*4
    erased=[(v,0) for v,m in H]
    assert not decoder_exists(tuple(m for v,m in H),tuple(m for v,m in erased))
    assert len(set(report))==1
    tick=tuple(2*(1-v)+m for v,m in H)
    erase=tuple(2*v for v,m in H)
    augmented=tuple((v, 'active '+str(v)+'; I retain my origin') for v,m in H)
    assert erase in endomorphisms((tick,),augmented)
    # Common decoder over id and swap fails on discrete memory.
    assert not decoder_exists((0,1,0,1),(0,1,1,0))
    return dict(commuting_swap=swap,irreversible_tail=tail,disjoint_two_cycles=double,
                strict_rank_three_state=strict3,four_cycle=nonblock,
                robust_not_task_congruence=nontask,
                narrative_erasure_witness='PASS (nonconstant report port preserved by erasure)',
                unknown_swap_decoder='impossible')

def integrity():
    base=Path(__file__).resolve().parents[3]
    expected={
      'iteration_01/report.txt':'3ee9746b15604023b11f4924f7a0df98911a1be034485e87e281972600159e1e',
      'iteration_01/checks/results.json':'306990b2f72e1a029dea281e7b7fc42c04a31b8c9fb4182c09e86f27d216e871',
      'outputs/iteration_01/MANIFEST-SHA256.txt':'d83b89bb5c4dd5b809989886d22b347bee7b7377252ea0af6c18417ecfe114fa'}
    result=[]
    for rel,digest in expected.items():
        p=base/rel
        if p.exists():
            actual=hashlib.sha256(p.read_bytes()).hexdigest();assert actual==digest
            result.append(dict(path=str(p),sha256=actual,unchanged=True))
        else:result.append(dict(path=str(p),available=False))
    return result

if __name__=='__main__':
    start=time.perf_counter()
    result=dict(status='PASS',date='2026-11-04',python=platform.python_version(),
                exhaustive=exhaustive(),special=special_cases(),inherited_integrity=integrity())
    result['seconds']=round(time.perf_counter()-start,5)
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'status':result['status'],'seconds':result['seconds'],
                      'exhaustive':result['exhaustive'],'special':result['special'],
                      'inherited_integrity':result['inherited_integrity']},indent=2))
