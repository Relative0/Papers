"""Exact profile DP checked against function-independent explicit tree enumeration.
Truth tuple index x uses coordinate i=(x>>i)&1; all computation integer.
"""
from functools import lru_cache
from itertools import product
from pathlib import Path
import json

def pareto(vectors):
    vectors=set(vectors)
    return tuple(sorted(v for v in vectors if not any(
        u!=v and all(a<=b for a,b in zip(u,v)) for u in vectors)))

@lru_cache(None)
def restrict(f,i,b):
    return tuple(v for x,v in enumerate(f) if (x>>i)&1==b)

@lru_cache(None)
def profiles(f,q,d):
    if len(set(f))==1:
        return (tuple(int(y==f[0]) for y in range(q)),)
    if d==0: return ()
    n=len(f).bit_length()-1
    candidates=[]
    for i in range(n):
        for a in profiles(restrict(f,i,0),q,d-1):
            for b in profiles(restrict(f,i,1),q,d-1):
                candidates.append(tuple(x+y for x,y in zip(a,b)))
    return pareto(candidates)

def witness(f,q,d,p,coords=None):
    n=len(f).bit_length()-1
    if coords is None: coords=tuple(range(n))
    if len(set(f))==1: return {'out':f[0]}
    for i in range(n):
        for a in profiles(restrict(f,i,0),q,d-1):
            for b in profiles(restrict(f,i,1),q,d-1):
                if tuple(x+y for x,y in zip(a,b))==p:
                    rest=coords[:i]+coords[i+1:]
                    return {'query':coords[i], 'zero':witness(restrict(f,i,0),q,d-1,a,rest),
                            'one':witness(restrict(f,i,1),q,d-1,b,rest)}
    raise AssertionError('missing backpointer')

@lru_cache(None)
def all_shapes(coords, xs):
    # No truth table and no dominance pruning; even constant-node refinements.
    result=[(0,(xs,))]
    for i in coords:
        rest=tuple(j for j in coords if j!=i)
        left=tuple(x for x in xs if not (x>>i)&1)
        right=tuple(x for x in xs if (x>>i)&1)
        for da,la in all_shapes(rest,left):
            for db,lb in all_shapes(rest,right):
                result.append((1+max(da,db),la+lb))
    return tuple(result)

def explicit_profiles(f,q):
    n=len(f).bit_length()-1
    by_depth=[set() for _ in range(n+1)]
    for depth,leaves in all_shapes(tuple(range(n)),tuple(range(2**n))):
        labels=[]
        for leaf in leaves:
            values={f[x] for x in leaf}
            if len(values)!=1: break
            labels.append(next(iter(values)))
        else:
            p=tuple(labels.count(y) for y in range(q))
            for d in range(depth,n+1): by_depth[d].add(p)
    return [pareto(vs) for vs in by_depth]

def evaluate_witness(f,t):
    leaves={}
    maxdepth=0
    for x in range(len(f)):
        s=t; path=[]
        while 'query' in s:
            i=s['query']; assert i not in [p[0] for p in path]
            b=(x>>i)&1; path.append((i,b)); s=s['one' if b else 'zero']
        assert s['out']==f[x]
        leaves[tuple(path)]=s['out']; maxdepth=max(maxdepth,len(path))
    return maxdepth,tuple(list(leaves.values()).count(y) for y in range(max(f)+1))

counts={'functions_compared':0,'depth_profile_equalities':0,'shape_function_pairs':0}
for n in range(4):
    for f in product(range(2),repeat=2**n):
        expected=explicit_profiles(f,2)
        for d in range(n+1):
            assert profiles(f,2,d)==expected[d]
            counts['depth_profile_equalities']+=1
        counts['functions_compared']+=1
        counts['shape_function_pairs']+=len(all_shapes(tuple(range(n)),tuple(range(2**n))))
for n in range(3):
    for f in product(range(3),repeat=2**n):
        expected=explicit_profiles(f,3)
        for d in range(n+1):
            assert profiles(f,3,d)==expected[d]
            counts['depth_profile_equalities']+=1
        counts['functions_compared']+=1
        counts['shape_function_pairs']+=len(all_shapes(tuple(range(n)),tuple(range(2**n))))

tradeoffs=[]; nontrivial_fronts=[]; scalar_choice_failures=[]
for code in range(2**16):
    f=tuple((code>>x)&1 for x in range(16))
    fs=[profiles(f,2,d) for d in range(5)]
    feasible=[d for d in range(5) if fs[d]]
    first=feasible[0]; kfirst=min(map(max,fs[first])); klast=min(map(max,fs[4]))
    if kfirst>klast and len(tradeoffs)<5:
        p=min(fs[first],key=lambda p:(max(p),sum(p),p))
        r=min(fs[4],key=lambda p:(max(p),sum(p),p))
        trees=[witness(f,2,first,p),witness(f,2,4,r)]
        for t in trees: evaluate_witness(f,t)
        tradeoffs.append({'code':code,'truth_lsb_first':f,'minimum_depth':first,
                          'profile_at_min_depth':p,'profile_at_depth4':r,'trees':trees})
    if len(fs[4])>1 and len(nontrivial_fronts)<5:
        nontrivial_fronts.append({'code':code,'truth_lsb_first':f,'frontier':fs[4]})
    # Check all retained profiles against a sibling with a highly skewed profile.
    if len(fs[4])>1 and len(scalar_choice_failures)<5:
        local=min(fs[4],key=lambda p:(max(p),sum(p),p))
        for sibling in [(1,4),(4,1),(1,5),(5,1)]:
            picked=max(a+b for a,b in zip(local,sibling))
            best=min(max(a+b for a,b in zip(p,sibling)) for p in fs[4])
            if picked>best:
                scalar_choice_failures.append({'code':code,'truth_lsb_first':f,'frontier':fs[4],
                    'scalar_selected':local,'sibling':sibling,'chosen_global_k':picked,'optimal_global_k':best})
                break

examples={}
for n in range(1,9):
    for name,f,want in [('AND',tuple(int(x==2**n-1) for x in range(2**n)),(n,1)),
                         ('OR',tuple(int(x!=0) for x in range(2**n)),(1,n)),
                         ('PARITY',tuple(x.bit_count()%2 for x in range(2**n)),(2**(n-1),)*2)]:
        assert profiles(f,2,n)==(want,)
        assert profiles(f,2,n-1)==()
        examples[f'{name}_{n}']=want

@lru_cache(None)
def greedy_scalar(f,q,d):
    if len(set(f))==1: return (tuple(int(y==f[0]) for y in range(q)),)
    if not d: return ()
    candidates=set()
    for i in range(len(f).bit_length()-1):
        for a in greedy_scalar(restrict(f,i,0),q,d-1):
            for b in greedy_scalar(restrict(f,i,1),q,d-1):
                candidates.add(tuple(x+y for x,y in zip(a,b)))
    if not candidates: return ()
    k=min(map(max,candidates))
    return tuple(sorted(p for p in candidates if max(p)==k))

depth_f=(0,0,0,0,1,0,1,0,1,0,1,0,0,0,1,0,0,1,1,1,1,0,1,0,1,1,0,0,0,0,1,1)
scalar_f=(1,0,0,0,1,1,1,1,1,0,1,0,1,0,1,1,0,0,0,0,1,0,1,1,1,0,1,1,1,0,0,1)
assert not profiles(depth_f,2,3)
assert profiles(depth_f,2,4)==((8,7),)
assert profiles(depth_f,2,5)==((7,7),)
assert profiles(scalar_f,2,5)==((7,9),(8,8))
assert min(map(max,greedy_scalar(scalar_f,2,5)))==9
counterexamples={}
for name,f in [('depth_tradeoff',depth_f),('scalar_failure',scalar_f)]:
    budget_data={}
    for d in [4,5]:
        ps=profiles(f,2,d)
        trees=[witness(f,2,d,p) for p in ps]
        for p,t in zip(ps,trees):
            actual_depth,actual_p=evaluate_witness(f,t)
            assert actual_depth<=d and actual_p==p
        root_fronts={}
        for i in range(5):
            root_fronts[str(i)]=pareto(tuple(x+y for x,y in zip(a,b))
                for a in profiles(restrict(f,i,0),2,d-1)
                for b in profiles(restrict(f,i,1),2,d-1))
        budget_data[str(d)]={'frontier':ps,'trees':trees,'root_frontiers':root_fronts}
    counterexamples[name]={'truth_lsb_first':f,'budgets':budget_data,
                         'greedy_scalar_at5':greedy_scalar(f,2,5)}

# Unequal sector ranks/counts: exact integer root-of-unity cancellation test.
# fine sector 0,1,2 map to output0; sector3,4 to output1; ranks1,2,3,1,2.
sector=[0,1,1,2,2,2,3,4,4]
label=[0,0,0,1,1]; exponent=[0,1,2,0,1]; K=3
twirl_checks=0
for a,b in product(range(len(sector)),repeat=2):
    same_output=label[sector[a]]==label[sector[b]]
    survives=same_output and (exponent[sector[a]]-exponent[sector[b]])%K==0
    assert survives==(sector[a]==sector[b]); twirl_checks+=1
# Fourier witness identity uses sum of Kth roots: zero unless phase difference0.
phase_checks=0
for k in range(1,17):
    for i,j in product(range(k),repeat=2):
        assert ((i-j)%k==0)==(i==j); phase_checks+=1

out={'status':'PASS','comparison_counts':counts,'boolean_n4_functions_searched':65536,
     'shape_counts':{str(n):len(all_shapes(tuple(range(n)),tuple(range(2**n)))) for n in range(4)},
     'tradeoffs':tradeoffs,'nontrivial_frontiers':nontrivial_fronts,
     'scalar_choice_failures':scalar_choice_failures,'family_checks':examples,
     'n5_counterexamples':counterexamples,'unequal_sector_twirl_pairs':twirl_checks,
     'fourier_character_pairs':phase_checks,
     'scope':'Exact integer enumeration/DP. No numerical channel SDP; general diamond claims analytic.'}
Path(__file__).with_name('verification_results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ['family_checks','nontrivial_frontiers','n5_counterexamples','scalar_choice_failures']},indent=2))
