"""Independent certificate: exact-inverse cliques and direct finite leaf joins."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from pathlib import Path
import json

D = Path(__file__).resolve().parent
six = range(6)
seven = range(7)
roles = (0, 1, 2)
triples = list(permutations(seven, 3))
bits = {t: 1 << j for j, t in enumerate(triples)}

def inverse(matrix):
    n = len(matrix)
    a = [[Fraction(value) for value in row] + [Fraction(i == j) for j in range(n)]
         for i, row in enumerate(matrix)]
    for h in range(n):
        pivot = next(i for i in range(h, n) if a[i][h])
        a[h], a[pivot] = a[pivot], a[h]
        divisor = a[h][h]
        a[h] = [v / divisor for v in a[h]]
        for i in range(n):
            if i != h and a[i][h]:
                coef = a[i][h]
                a[i] = [u - coef*v for u, v in zip(a[i], a[h])]
    return [row[n:] for row in a]

def rectangles():
    m = [[int(x != y) + int((x,y) == (0,1)) for y in six] for x in six]
    inv = inverse(m)
    assert all((6*q).denominator == 1 for row in inv for q in row)
    adj = [[int(6*q) for q in row] for row in inv]
    assert all(sum(m[x][j]*adj[j][y] for j in six) == 6*(x==y) for x in six for y in six)
    subsets = [frozenset(s) for k in range(1,6) for s in combinations(six,k)]
    @lru_cache(None)
    def cross(c,b):
        return sum(adj[i][j] for i in c for j in b)
    vertices = [(b,c) for b in subsets for c in subsets if b.isdisjoint(c) and cross(c,b)==6]
    links = [0]*len(vertices)
    for i,(b,c) in enumerate(vertices):
        for j in range(i+1,len(vertices)):
            q,r = vertices[j]
            if cross(c,q)==0 and cross(r,b)==0:
                links[i] |= 1<<j
    cliques = []
    depth = Counter()
    def extend(group, mask):
        depth[len(group)] += 1
        if len(group)==6:
            boxes = [vertices[v] for v in group]
            assert all(sum(x in b and y in c for b,c in boxes) == m[x][y] for x in six for y in six)
            cliques.append(tuple(sorted(tuple(0 if x in b else 1 if x in c else 2 for x in six)
                                        for b,c in boxes)))
            return
        while mask.bit_count() >= 6-len(group):
            low = mask & -mask
            mask ^= low
            v = low.bit_length()-1
            extend(group+[v], mask & links[v])
    extend([], (1<<len(vertices))-1)
    prior = json.loads((D/'leaf.json').read_text())['templates']
    assert set(cliques) == {tuple(sorted(tuple(w) for w in s)) for s in prior}
    return sorted(cliques), dict(vertices=len(vertices), edges=sum(g.bit_count() for g in links),
                                 cliques=len(cliques), nodes_by_depth=dict(depth), scaled_inverse=adj)

@lru_cache(None)
def covered(row):
    return sum(bits[t] for t in triples if tuple(row[x] for x in t)==roles)

def examine(phases, options):
    groups = []
    star = []
    for x,phase in zip(range(2,7),phases):
        # The phase is the leaf role. Fix the plus-oriented cyclic order (anchor A, anchor B, leaf).
        t = [None]*3
        t[phase], t[(phase+1)%3], t[(phase+2)%3] = x, 0, 1
        star.append(tuple(t))
        side = [a for a in roles if a!=phase]
        points = [t[a] for a in side] + [i for i in seven if i not in t]
        def word(w):
            assignment = {x:phase}
            for z,h in zip(points,w):
                assignment[z] = (side+[phase])[h]
            return tuple(assignment[z] for z in seven)
        groups.append([frozenset(word(w) for w in template) for template in options])
    allowed_double = sum(bits[t] for t in star)
    visits = Counter()
    abandon = Counter()
    def join(level, used, seen, doubled):
        visits[level] += 1
        if level == len(groups):
            return
        x, special = level+2, phases[level]
        for opt in groups[level]:
            if any(row[x]==special and row not in opt for row in used):
                abandon['missing_previously_used_row'] += 1
                continue
            fresh = opt-used
            if any(any(row[y+2]==phases[y] for y in range(level)) for row in fresh):
                abandon['adds_row_to_closed_slice'] += 1
                continue
            if len(used)+len(fresh)>20:
                abandon['row_budget'] += 1
                continue
            u,v = seen,doubled
            for row in fresh:
                box = covered(row)
                overlap = box & u
                if overlap & (~allowed_double | v): break
                u |= box
                v |= overlap
            else:
                join(level+1,used|fresh,u,v)
                continue
            abandon['exceeds_210_cell_target'] += 1
    join(0,frozenset(),0,0)
    assert visits[5]==0
    return dict(leaf_roles=phases, visits=[visits[i] for i in range(6)], rejections=dict(abandon))

def group_count():
    # Exact independent action on all 243 normalized coherent stars.
    patterns=set(product(roles,repeat=5))
    sizes=[]
    while patterns:
        r=min(patterns)
        orb={tuple(q[r[x]] for x in p) for p in permutations(range(5)) for q in permutations(roles)}
        assert orb <= patterns
        patterns-=orb
        sizes.append([sorted(Counter(r).values(),reverse=True), len(orb)])
    return sizes

def control():
    source = D.parent/'recoverable-memory-s7-c360b3cc'/'verified.json'
    rr = [tuple(map(int,w)) for w in json.loads(source.read_text())['rows']]
    choices = {t:[j for j,r in enumerate(rr) if all(r[x]==i for i,x in enumerate(t))]
               for t in triples}
    assert len(rr)==21 and all(choices.values())
    assert all(i == rr[choices[g[:3]][0]][g[i]] for g in permutations(seven) for i in roles)
    deletion = [sum(v==[j] for v in choices.values()) for j in range(21)]
    assert min(deletion)>0
    return dict(rows=len(rr),targets=len(choices),permutations=5040,histories=15120,
                multiplicity=dict(Counter(map(len,choices.values()))),sources_deleted_one_row_missing=deletion)

if __name__=='__main__':
    options, meta = rectangles()
    profiles = group_count()
    tests=[]
    for counts,_ in profiles:
        phases=[j for j,c in enumerate(counts) for _ in range(c)]
        tests.append(examine(phases, options))
    result=dict(local=meta, phase_orbits=profiles, direct_leaf_joins=tests, control=control())
    (D/'independent.json').write_text(json.dumps(result,indent=2))
    print('Independent cliques',meta['cliques'],'stars',[(t['leaf_roles'],t['visits']) for t in tests])
    print('21-row control',result['control'])

