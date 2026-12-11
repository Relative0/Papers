"""Independent counts by Burnside on each triangle multiset and on its balanced decorations."""
from collections import Counter
from itertools import permutations, combinations, combinations_with_replacement, product
from functools import cache
from pathlib import Path
import json
P=list(permutations(range(7))); L=list(permutations(range(3)))
tri=list(combinations(range(7),3)); ti={t:i for i,t in enumerate(tri)}
maps=[tuple(ti[tuple(sorted(p[j] for j in t))] for t in tri) for p in P]
even=[i for i,l in enumerate(L) if sum(l[a]>l[b] for a,b in combinations(range(3),2))%2==0]
@cache
def choices(m):
    triples=[(a,b,m-a-b) for a in range(m+1) for b in range(m-a+1)]
    out=[]
    for a,b in product(triples,repeat=2):
        ai,bi=iter(a),iter(b)
        out.append(tuple(next(ai) if j in even else next(bi) for j in range(6)))
    return out
@cache
def fixed(m,perm):
    return sum(all(x[j]==x[k] for j,k in enumerate(perm)) for x in choices(m))
def orbit_count(g):
    mult=Counter(g);total=n=0
    for p,mp in zip(P,maps):
        if tuple(sorted(mp[i] for i in g))!=g:continue
        cycles=[]; unseen=set(g)
        while unseen:
            j=min(unseen); cycle=[]
            while j in unseen:
                cycle.append(j);unseen.remove(j);j=mp[j]
            cycles.append(cycle)
        for l in L:
            value=1
            for cycle in cycles:
                t=tri[cycle[0]]
                idx=[]
                for w in permutations(t):
                    for _ in cycle:w=tuple(p[w[k]] for k in l)
                    idx.append(L.index(tuple(t.index(i) for i in w)))
                value*=fixed(mult[cycle[0]],tuple(idx))
            total+=value;n+=1
    assert total%n==0
    return total//n
seen=set();result={}
for g in combinations_with_replacement(range(len(tri)),5):
    if g in seen:continue
    seen.update(tuple(sorted(mp[i] for i in g)) for mp in maps)
    if len(set().union(*(tri[i] for i in g)))==7:
        name=','.join(''.join(map(str,tri[i])) for i in g)
        result[name]=orbit_count(g)
assert len(seen)==575757 and len(result)==150 and sum(result.values())==567454
Path(__file__).with_name('orbit-counts.json').write_text(json.dumps(result,indent=2)+'\n')
print(len(result),sum(result.values()))
