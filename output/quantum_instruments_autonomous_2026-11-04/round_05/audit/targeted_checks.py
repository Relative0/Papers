"""Count ALL nonrepeated coordinate trees for selected n=5 examples.

Uses original input subsets and depth/profile multiplicity tables. No dominance
or local-scalar pruning. Thus this independently verifies bounded-budget optima.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json

base=Path(__file__).parent
found=json.loads((base/'independent_checks.json').read_text())['search']['examples']

def census(values):
    @lru_cache(None)
    def recur(xs,unused):
        out=Counter()
        labels={values[x] for x in xs}
        if len(labels)==1:
            y=next(iter(labels)); out[(0,int(y==0),int(y==1))]=1
        for i in unused:
            rest=tuple(j for j in unused if j!=i)
            p0=recur(tuple(x for x in xs if not ((x>>i)&1)),rest)
            p1=recur(tuple(x for x in xs if ((x>>i)&1)),rest)
            for (h0,a0,b0),count0 in p0.items():
                for (h1,a1,b1),count1 in p1.items():
                    out[(1+max(h0,h1),a0+a1,b0+b1)]+=count0*count1
        return out
    n=(len(values)-1).bit_length()
    tally=recur(tuple(range(2**n)),tuple(range(n)))
    bybudget=[]
    for d in range(n+1):
        valid=[(h,a,b) for h,a,b in tally if h<=d]
        K=min((max(a,b) for h,a,b in valid),default=None)
        bybudget.append({'budget':d,'optimal_K':K,'trees':sum(tally[t] for t in valid),'profiles_at_K':sorted(set((a,b) for h,a,b in valid if max(a,b)==K))})
    return {'total_trees_counted':sum(tally.values()),'distinct_depth_profile_triples':len(tally),'budget_results':bybudget}

def eval_tree(t,x):
    while 'query' in t: t=t['one' if (x>>t['query'])&1 else 'zero']
    return t['output']

out={}
for key,case in found.items():
    values=case['values']; result=census(values)
    if key=='depth_tradeoff':
        assert result['budget_results'][3]['optimal_K'] is None
        assert result['budget_results'][4]['optimal_K']==8
        assert result['budget_results'][5]['optimal_K']==7
        for t in case['trees']:
            assert all(eval_tree(t,x)==y for x,y in enumerate(values))
    if key=='local_scalar_failure':
        assert result['budget_results'][5]['optimal_K']==8
    out[key]=result
out['status']='PASS'
(base/'targeted_checks.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
