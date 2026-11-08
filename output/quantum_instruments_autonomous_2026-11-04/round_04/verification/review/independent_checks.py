"""Independent tree enumeration/profile-DP audit; little-endian variable order."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import json, random

def pareto(ps):
    ps=set(ps)
    return tuple(sorted(p for p in ps if not any(q!=p and all(a<=b for a,b in zip(q,p)) for q in ps)))

def split(v,i,b):
    return tuple(y for x,y in enumerate(v) if (x>>i)&1==b)

@lru_cache(None)
def profiles(v,d,q=2):
    if len(set(v))==1:
        return (tuple(int(j==v[0]) for j in range(q)),)
    if not d: return ()
    n=(len(v)-1).bit_length()
    return pareto(tuple(a+b for a,b in zip(p,r)) for i in range(n)
                  for p in profiles(split(v,i,0),d-1,q)
                  for r in profiles(split(v,i,1),d-1,q))

@lru_cache(None)
def local_scalar(v,d,q=2):
    if len(set(v))==1:
        return (tuple(int(j==v[0]) for j in range(q)),)
    if not d: return ()
    n=(len(v)-1).bit_length()
    ps=set(tuple(a+b for a,b in zip(p,r)) for i in range(n)
           for p in local_scalar(split(v,i,0),d-1,q)
           for r in local_scalar(split(v,i,1),d-1,q))
    return tuple(sorted(p for p in ps if max(p)==min(map(max,ps)))) if ps else ()

def enumerate_actual_trees(values,q):
    # Different representation/recursion: actual subsets of original inputs;
    # no DP, no Pareto pruning, and even gratuitous constant-node splits allowed.
    n=(len(values)-1).bit_length()
    def rec(xs,unused):
        labels={values[x] for x in xs}
        trees=[]
        if len(labels)==1:
            y=next(iter(labels)); trees.append((0,tuple(int(j==y) for j in range(q))))
        for i in unused:
            zero=tuple(x for x in xs if not (x>>i)&1)
            one=tuple(x for x in xs if (x>>i)&1)
            remain=tuple(j for j in unused if j!=i)
            for h0,p0 in rec(zero,remain):
                for h1,p1 in rec(one,remain):
                    trees.append((1+max(h0,h1),tuple(a+b for a,b in zip(p0,p1))))
        return trees
    return rec(tuple(range(2**n)),tuple(range(n)))

def witness(v,d,target,q=2,indices=None):
    if indices is None: indices=tuple(range((len(v)-1).bit_length()))
    if len(set(v))==1: return {'output':v[0]}
    for i,original in enumerate(indices):
        v0=split(v,i,0); v1=split(v,i,1)
        for p in profiles(v0,d-1,q):
            for r in profiles(v1,d-1,q):
                if tuple(a+b for a,b in zip(p,r))==target:
                    remain=indices[:i]+indices[i+1:]
                    return {'query':original,'zero':witness(v0,d-1,p,q,remain),'one':witness(v1,d-1,r,q,remain)}
    raise AssertionError((v,d,target))

def bounded_checks():
    functions=trees=compares=0
    for q,maxn in [(2,3),(3,2)]:
      for n in range(0,maxn+1):
        for v in product(range(q),repeat=2**n):
            raw=enumerate_actual_trees(v,q); functions+=1; trees+=len(raw)
            for d in range(n+1):
                actual=pareto(p for h,p in raw if h<=d)
                assert actual==profiles(v,d,q),(v,d,actual,profiles(v,d,q))
                compares+=1
    return {'functions':functions,'actual_trees_enumerated':trees,'budget_frontiers_compared':compares}

def find_examples():
    examples={}; scanned=0
    for n in [3,4,5]:
        rng=random.Random(43117)
        vals=product(range(2),repeat=2**n) if n<=4 else (tuple(rng.randrange(2) for _ in range(32)) for j in range(10000))
        for v in vals:
            v=tuple(v); scanned+=1
            front=[profiles(v,d) for d in range(n+1)]
            kval=[min(map(max,p)) if p else None for p in front]
            if 'depth_tradeoff' not in examples:
                for d in range(n):
                    if kval[d] is not None and kval[d+1]<kval[d]:
                        low=min(front[d],key=lambda p:(max(p),sum(p),p)); high=min(front[d+1],key=lambda p:(max(p),sum(p),p))
                        examples['depth_tradeoff']={'n':n,'values':v,'budgets':[d,d+1],'K':[kval[d],kval[d+1]],'profiles':[low,high],'trees':[witness(v,d,low),witness(v,d+1,high)]}
                        break
            if 'local_scalar_failure' not in examples:
                for d in range(n+1):
                    bad=local_scalar(v,d)
                    if bad and min(map(max,bad))>kval[d]:
                        examples['local_scalar_failure']={'n':n,'values':v,'budget':d,'correct_frontier':front[d],'greedy_profiles':bad,'optimal_K':kval[d]}
                        break
            if 'total_leaf_failure' not in examples:
                for d,p in enumerate(front):
                    if p:
                        total=min(map(sum,p)); best_of_total=min(max(t) for t in p if sum(t)==total)
                        if best_of_total>kval[d]:
                            examples['total_leaf_failure']={'n':n,'values':v,'budget':d,'frontier':p,'minimum_total':total,'best_K_at_min_total':best_of_total,'optimal_K':kval[d]}
                            break
            # Root n>=4 states are not reused, so bound memory.
            if n>=4 and scanned%500==0:
                profiles.cache_clear(); local_scalar.cache_clear()
            if len(examples)==3: return {'functions_scanned':scanned,'examples':examples}
    return {'functions_scanned':scanned,'examples':examples}

if __name__=='__main__':
    checks=bounded_checks()
    print(json.dumps(checks),flush=True)
    examples=find_examples()
    result={'status':'PASS','exact_tree_checks':checks,'search':examples,'scope':'Exact integer enumeration for all Boolean n<=3 and ternary-output n<=2; bounded Boolean witness search n<=5. No diamond-norm SDP; recovery theorem analytic.'}
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2),flush=True)
