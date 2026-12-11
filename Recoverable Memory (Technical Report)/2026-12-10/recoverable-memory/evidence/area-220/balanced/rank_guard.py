from itertools import permutations,product
from collections import Counter
from functools import lru_cache
@lru_cache(None)
def det(m):
    if len(m)==1:return m[0][0]
    return sum((-1)**j*x*det(tuple(r[:j]+r[j+1:] for r in m[1:])) for j,x in enumerate(m[0]) if x)
def parity(p):return sum(p[i]>p[j] for i in range(3) for j in range(i+1,3))%2
perms=list(permutations(range(3)));counts=Counter()
for u,v in product([p for p in perms if not parity(p)],[p for p in perms if parity(p)]):
    for role in range(3):
        m=[[int(i!=j) for j in range(1,7)] for i in range(1,7)]
        for w in (u,v):
            if w[role]==0:
                i,j=(x for n,x in enumerate(w) if n!=role);m[i-1][j-1]+=1
        counts[det(tuple(map(tuple,m)))]+=1
assert sum(counts.values())==27 and 0 not in counts
print('Degree-one rank guard verifies all 27 local matrices up to relabeling:',sorted(counts.items()))
