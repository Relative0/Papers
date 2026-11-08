"""Fresh exact checks; standard library only; no prior checker imports."""
from fractions import Fraction as F
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random

HERE = Path(__file__).resolve().parent
counts = Counter()

def check(ok, kind):
    counts[kind] += 1
    if not ok:
        raise AssertionError((kind, dict(counts)))

def tree(n, root, second0, second1):
    def order(second):
        return (root, second) + tuple(i for i in range(n) if i not in (root, second))
    return (order(second0), order(second1))

def leaf(t, x):
    first = (x >> t[0][0]) & 1
    history = []
    for i in t[first]:
        bit = (x >> i) & 1
        history.append((i, bit))
        if bit != first:
            return (0, tuple(history))
    return (1, tuple(history))

def evaluate(n, policies, expected_optimal=None, full_matrix=False):
    N = 1 << n
    support = sorted({1 << i for i in range(n)} | {(N-1) ^ (1 << i) for i in range(n)})
    check(len(support) == 2*n, 'distinct_extreme_inputs')
    check(sum(w for _, w in policies) == 1, 'normalized_weights')
    lam = F(n+2, 2*n*n)
    B = [[F(0) for _ in range(n)] for _ in range(n)]
    masses = []
    for t, w in policies:
        root, a, b = t[0][0], t[0][1], t[1][1]
        check(t[1][0] == root, 'shared_root')
        check(all(sorted(o) == list(range(n)) for o in t), 'complete_orders')
        B[root][a] += w
        B[b][root] += w
        m = Counter(leaf(t, x) for x in support)
        masses.append(m)
        check(sum(F(v, 2*n)**2 for v in m.values()) == lam, 'universal_energy')
    values, cuts, histories = {}, {}, {}
    for x in range(N):
        hs = [leaf(t, x) for t, _ in policies]
        histories[x] = hs
        check(all(h[0] == int(x in (0, N-1)) for h in hs), 'full_cube_correctness')
        if x in (0, N-1):
            continue
        direct = sum(w*F(m[h], 2*n) for (_,w),m,h in zip(policies,masses,hs))
        crossing = sum(B[i][j] for i in range(n) for j in range(n)
                       if not ((x >> i)&1) and ((x >> j)&1))
        check(direct == (1+crossing)/F(2*n), 'direct_leaf_vs_directed_cut')
        values[x], cuts[x] = direct, crossing
    check(sum(values[x] for x in support)/F(2*n) == lam, 'q_energy')
    kkt = all(v >= lam for v in values.values())
    degree = all(sum(B[i]) == F(2,n) and sum(B[j][i] for j in range(n)) == F(2,n)
                 for i in range(n))
    cut_ok = all(c >= F(2,n) for c in cuts.values())
    check(kkt == (degree and cut_ok), 'criterion_equivalence')
    if expected_optimal is not None:
        check(kkt == expected_optimal, 'expected_optimality')
    if kkt:
        check(all(w <= F(2,n) for _,w in policies), 'general_weight_bound')
        if all(t[0][1] == t[1][1] for t,_ in policies):
            check(all(w <= F(1,n) for _,w in policies), 'fixed_second_weight_bound')
    if full_matrix:
        fiber = list(range(1, N-1))
        for x in fiber:
            for y in fiber:
                # Build the actual collision entries, not the cut surrogate.
                c = sum(w for k,(_,w) in enumerate(policies) if histories[x][k] == histories[y][k])
                check(0 <= c <= 1, 'collision_entries')
            cq = sum(sum(w for k,(_,w) in enumerate(policies)
                         if histories[x][k] == histories[y][k]) for y in support)/F(2*n)
            check(cq == values[x], 'full_collision_matrix_row')
        check(all(histories[0][k] != histories[N-1][k] for k in range(len(policies))), 'one_fiber_identity')
    return {'n': n, 'policies': len(policies), 'optimal': kkt,
            'lambda': str(lam), 'error': str(2*(1-lam)) if kkt else None,
            'minimum_cut': str(min(cuts.values()))}

cases = []
for n in (4,6,8,10,12):
    policies = [(tree(n,r,(r+1)%n,(r-1)%n), F(2,n)) for r in range(0,n,2)]
    cases.append(evaluate(n, policies, True, full_matrix=n <= 6))

# Existing fixed-order construction and arbitrary alternative completions.
for n in range(3,9):
    policies = [(tree(n,r,(r+1)%n,(r+1)%n), F(1,n)) for r in range(n)]
    cases.append(evaluate(n, policies, True))

# Degree balance alone is insufficient: disjoint fixed pairs have a zero cut.
cases.append(evaluate(4, [(tree(4,0,1,1),F(1,2)),(tree(4,2,3,3),F(1,2))], False, True))

rng = random.Random(20261105)
for n in range(3,8):
    for trial in range(12):
        policies = []
        raw = [rng.randrange(1,8) for _ in range(n+2)]
        for weight in raw:
            r = rng.randrange(n)
            other = [i for i in range(n) if i != r]
            t = list(tree(n,r,rng.choice(other),rng.choice(other)))
            for b in (0,1):
                tail = list(t[b][2:]); rng.shuffle(tail)
                t[b] = t[b][:2]+tuple(tail)
            policies.append((tuple(t), F(weight,sum(raw))))
        evaluate(n, policies, full_matrix=n <= 4)

# Exact reconstruction of a fractional directed subtour point: convex mixture
# of three directed Hamiltonian cycles; independently check all graph cuts.
for n in range(3,8):
    z = [[F(0) for _ in range(n)] for _ in range(n)]
    for mass in (F(1,2), F(1,3), F(1,6)):
        order = list(range(n)); rng.shuffle(order)
        for i,j in zip(order,order[1:]+order[:1]):
            z[i][j] += mass
    policies = [(tree(n,r,a,b),z[r][a]*z[b][r]/n)
                for r in range(n) for a in range(n) for b in range(n)
                if z[r][a]*z[b][r] > 0]
    reconstructed = [[F(0) for _ in range(n)] for _ in range(n)]
    for t,w in policies:
        r,a,b=t[0][0],t[0][1],t[1][1]
        reconstructed[r][a] += w; reconstructed[b][r] += w
    check(all(reconstructed[i][j] == F(2,n)*z[i][j] for i in range(n) for j in range(n)),
          'subtour_realization')
    evaluate(n, policies, True)

# Explicit n=4 controller, persisted for review.
explicit = [{'weight':'1/2','order_if_first_zero':list(tree(4,r,(r+1)%4,(r-1)%4)[0]),
             'order_if_first_one':list(tree(4,r,(r+1)%4,(r-1)%4)[1])} for r in (0,2)]
result = {'status':'PASS','arithmetic':'exact fractions; no optimizer or earlier checker imports',
          'counts':dict(counts),'total_assertions':sum(counts.values()),'cases':cases,
          'four_bit_controller':explicit,
          'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'limits':'Finite checks supplement written proofs; not independent peer review or a formal proof.'}
(HERE/'extension_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':result['status'],'counts':dict(counts),'total':sum(counts.values()),'cases':cases},indent=2))
