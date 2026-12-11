"""Check the small-excess reduction and the 22 residual equations using word multiplicities."""
from collections import Counter
from itertools import combinations, permutations, product
import json
from pathlib import Path

points = range(7)
triples = tuple(permutations(points, 3))
target = {t: i for i, t in enumerate(triples)}
words = tuple(product(range(3), repeat=7))

def covered(word):
    return tuple(target[t] for t in product(*[[i for i in points if word[i] == role] for role in range(3)]))

box = {word: covered(word) for word in words}
sizes = Counter(map(len, box.values()))
assert sorted(sizes) == [0, 5, 8, 9, 12]
assert 5*5 + 15*12 < 210
# Six terms with an exact diagonal inverse pairing in a nonsingular J-I factorization.
# Disjoint row and column supports make the pairing (1/5)*|A|*|B|.
for word, cells in box.items():
    for x in points:
        role = word[x]
        off = [r for r in range(3) if r != role]
        if word.count(off[0]) * word.count(off[1]) == 5:
            assert sorted(map(word.count, range(3))) == [1, 1, 5]
            assert len(cells) == 5
# Every set of <=2 triangles misses a point, as used with pointwise rank.
faces = list(combinations(points,3))
assert all(len(set(a)|set(b)) < 7 for a in faces for b in faces)
# For the 213 odd case evaluate nonzero support bound for every possible starting face.
for f in faces:
    others = [set(combinations(sorted((*f,x)),3)) - {f} for x in set(points)-set(f)]
    assert len(others)==4 and len(set.union(*others))==sum(map(len, others))
# Check a locally independent refutation for the 22 final area-218 joins.
# Integer variables u[w]>=0 have no distinctness or slot constraint.
def propagate(rows, demand):
    lower = [0]*len(rows)
    upper = [min(demand[t] for t in cells) for cells in rows]
    adjacent = [[i for i,cells in enumerate(rows) if t in cells] for t in range(len(demand))]
    steps = 0
    while True:
        changed = False
        for t,ids in enumerate(adjacent):
            lo=sum(lower[i] for i in ids)
            hi=sum(upper[i] for i in ids)
            if lo > demand[t] or hi < demand[t]:
                return True,steps
            for i in ids:
                L=max(lower[i],demand[t]-hi+upper[i])
                U=min(upper[i],demand[t]-lo+lower[i])
                if L>U:
                    return True,steps
                if L>lower[i] or U<upper[i]:
                    lower[i],upper[i]=L,U
                    changed=True
        steps+=1
        if not changed:
            return False, steps

assert propagate([(0,1)],[2,2])[0] is False   # requires two copies of one row
assert propagate([(0,1)],[1,2])[0] is True    # individual cell bounds conflict

root=Path(__file__).resolve().parent/'round-next-2026-11-26/results'
geo=json.loads((root/'memory-geo-17.json').read_bytes())
records=json.loads((root/'memory-completions.json').read_bytes())['records']
assert len(records)==22
hist=Counter()
for rec in records:
    cap=[1]*210
    for t in geo['blocks'][rec['block']]['extras']:
        cap[target[tuple(t)]]+=1
    for word in map(tuple,rec['fixed_rows']):
        for j in box[word]:
            cap[j]-=1
    assert min(cap)>=0 and sum(cap)==100 and cap==rec['remaining']
    assert rec['slots']==9
    candidates=list(map(tuple,rec['candidate_rows']))
    assert len(set(candidates))==len(candidates)
    all_eligible = {w for w,cells in box.items() if cells and all(cap[t] for t in cells)}
    assert set(candidates)==all_eligible
    failed,steps=propagate([box[w] for w in sorted(all_eligible)],cap)
    assert failed, rec['block']
    hist[steps]+=1
print(json.dumps({'word_areas':dict(sorted(sizes.items())), 'integer_residual_conflicts':len(records),
                  'complete_rounds_before_conflict':dict(sorted(hist.items())),
                  'positive_multiplicity_control':True},indent=2))
