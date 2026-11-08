"""Bounded exact CPU checks for the topology/capacity report (standard library).

Run: python outputs/iteration_01/exact_checks.py
This writes only checks.json beside this script. Proofs are in report.txt.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import time


def subsets(values):
    values = tuple(values)
    for k in range(len(values) + 1):
        yield from combinations(values, k)


def quotient(tests, selected):
    n = len(tests[0]) if tests else 1
    return sorted({tuple(tests[j][x] for j in selected) for x in range(n)})


def leq(x, y):
    return all(a <= b for a, b in zip(x, y))


def order_complex(points):
    cells = defaultdict(list)
    for size in range(1, len(points) + 1):
        for simplex in combinations(points, size):
            if all(leq(simplex[i], simplex[i+1]) for i in range(size-1)):
                cells[size-1].append(simplex)
    return dict(cells)


def rank_f2(columns):
    pivots = {}
    for column in columns:
        while column:
            p = column.bit_length()-1
            if p in pivots:
                column ^= pivots[p]
            else:
                pivots[p] = column
                break
    return len(pivots)


def betti(cells):
    dim = max(cells)
    ranks = {0: 0, dim+1: 0}
    for d in range(1, dim+1):
        rows = {s: i for i, s in enumerate(cells[d-1])}
        columns = []
        for s in cells[d]:
            col = 0
            for i in range(len(s)):
                col ^= 1 << rows[s[:i]+s[i+1:]]
            columns.append(col)
        ranks[d] = rank_f2(columns)
    return [len(cells[d])-ranks[d]-ranks[d+1] for d in range(dim+1)]


def boundary(simplex):
    if len(simplex) == 1:
        return {}
    return {simplex[:i]+simplex[i+1:]: (-1)**i for i in range(len(simplex))}


def add_chain(target, simplex, coefficient):
    target[simplex] += coefficient
    if target[simplex] == 0:
        del target[simplex]


def check_projection(fine_cells, coarse_cells, project):
    coarse = {d: set(ss) for d, ss in coarse_cells.items()}
    def mapped(s):
        result = tuple(project(v) for v in s)
        if len(set(result)) < len(result):
            return None
        assert result in coarse[len(result)-1]
        return result
    count = 0
    for ss in fine_cells.values():
        for s in ss:
            image = mapped(s)
            left = boundary(image) if image else {}
            right = defaultdict(int)
            for face, sign in boundary(s).items():
                image_face = mapped(face)
                if image_face is not None:
                    add_chain(right, image_face, sign)
            assert left == dict(right), (s, left, right)
            count += 1
    return count


def success(tests, selected, prior, labels):
    masses = defaultdict(lambda: defaultdict(Fraction))
    for x, weight in enumerate(prior):
        signature = tuple(tests[j][x] for j in selected)
        masses[signature][labels[x]] += weight
    return sum((max(row.values()) for row in masses.values()), Fraction())


def budget_success(tests, k):
    n = len(tests[0])
    @lru_cache(None)
    def solve(support, remaining):
        if remaining == 0 or len(support) == 1:
            return 1  # # correctly recoverable uniform states, one per leaf
        best = 1
        for q in tests:
            left = tuple(x for x in support if q[x] == 0)
            right = tuple(x for x in support if q[x] == 1)
            if left and right:
                best = max(best, solve(left, remaining-1)+solve(right, remaining-1))
        return best
    return Fraction(solve(tuple(range(n)), k), n)


def exact_cost(tests):
    n = len(tests[0])
    @lru_cache(None)
    def solve(support):
        if len(support) == 1:
            return Fraction(), 0
        candidates = []
        for q in tests:
            left = tuple(x for x in support if q[x] == 0)
            right = tuple(x for x in support if q[x] == 1)
            if left and right:
                a, aw = solve(left)
                b, bw = solve(right)
                candidates.append((1+(len(left)*a+len(right)*b)/len(support), 1+max(aw,bw)))
        assert candidates
        return min(c[0] for c in candidates), min(c[1] for c in candidates)
    avg, worst = solve(tuple(range(n)))
    return {"expected": str(avg), "worst": worst}


def topology_opens(tests):
    n = len(tests[0])
    universe = frozenset(range(n))
    opens = {frozenset(), universe}
    opens.update(frozenset(i for i in range(n) if q[i]) for q in tests)
    while True:
        old = set(opens)
        for a, b in product(old, repeat=2):
            opens.add(a | b)
            opens.add(a & b)
        if old == opens:
            return opens


def main():
    started = time.perf_counter()
    totals = Counter()
    rows = []
    for n in range(2, 9):
        for family in ("anchored_singletons", "thresholds"):
            tests = [tuple(int(x == j) if family == "anchored_singletons" else int(x >= j)
                           for x in range(n)) for j in range(1, n)]
            # Same non-discrete background poset for both families: 0 < x for x>0.
            # Isotonicity makes every structural thinning inclusion the identity,
            # on the full carrier and on every answer support.
            assert all(q[0] <= q[x] for q in tests for x in range(1,n))
            prior = [Fraction(1,n)] * n
            complexes = {}
            for j in subsets(range(n-1)):
                points = quotient(tests, j)
                cells = order_complex(points)
                assert len(points) == len(j)+1
                assert betti(cells) == [1]+[0]*max(cells)
                assert success(tests, j, prior, list(range(n))) == Fraction(len(j)+1,n)
                assert any(all(leq(p, v) for v in points) for p in points)  # minimum => cone
                complexes[j] = cells
                totals["quotient_complexes"] += 1
            for coarse_j, coarse_cells in complexes.items():
                for e in set(range(n-1))-set(coarse_j):
                    fine_j = tuple(sorted((*coarse_j,e)))
                    indices = [fine_j.index(j) for j in coarse_j]
                    project = lambda p, indices=indices: tuple(p[i] for i in indices)
                    totals["integer_chain_identities"] += check_projection(complexes[fine_j], coarse_cells, project)
                    totals["coordinate_forgetting_maps"] += 1
            capacity = []
            for k in range(n):
                actual = budget_success(tests, k)
                expected = Fraction(min(k+1,n) if family == "anchored_singletons" else min(2**k,n),n)
                assert actual == expected
                capacity.append(str(actual))
            cost = exact_cost(tests)
            if family == "anchored_singletons":
                assert cost["expected"] == str(Fraction(n+1,2)-Fraction(1,n))
                assert cost["worst"] == n-1
            rows.append({"n":n, "family":family, "budget_success_k_0_to_n_minus_1":capacity,"exact_identification_cost":cost})

    a = [(0,0,1,1),(1,1,0,0),(0,1,0,1),(1,0,1,0)]
    b = [tuple(int(x==i) for x in range(4)) for i in range(4)]
    assert topology_opens(a) == topology_opens(b)
    assert len(topology_opens(a)) == 16
    assert exact_cost(a) == {"expected":"2", "worst":2}
    assert exact_cost(b) == {"expected":"9/4", "worst":3}
    assert budget_success(a,2) == 1 and budget_success(b,2) == Fraction(3,4)

    # Independent brute-force decoder check of the fiber Bayes formula.
    for test_family in ("anchored_singletons", "thresholds"):
        tt = [tuple(int(x==j) if test_family=="anchored_singletons" else int(x>=j)
                    for x in range(4)) for j in (1,2,3)]
        for js in subsets(range(3)):
            points = quotient(tt,js)
            for labels in product((0,1),repeat=4):
                for weights in ([Fraction(1,4)]*4,[Fraction(7,10),Fraction(1,10),Fraction(1,10),Fraction(1,10)]):
                    best = Fraction()
                    for outputs in product((0,1),repeat=len(points)):
                        decoder = dict(zip(points,outputs))
                        score = sum((weights[x] for x in range(4)
                                     if decoder[tuple(tt[j][x] for j in js)]==labels[x]),Fraction())
                        best = max(best,score)
                    assert best == success(tt,js,weights,labels)
                    totals["brute_force_Bayes_decoder_cases"] += 1

    tests = [tuple(int(x==j) for x in range(4)) for j in (1,2,3)]
    schedule = [(),(0,),(0,1),(1,),(1,2),(2,),(0,2),(0,1,2)]
    zigzag = [{"retained_tests":[j+1 for j in js],"quotient_points":len(js)+1,
               "identity_success":str(success(tests,js,[Fraction(1,4)]*4,range(4))),
               "betti_F2":betti(order_complex(quotient(tests,js)))} for js in schedule]

    # Explicit split completion: O_{1} -> O_{1,2}; bottom splits into 0 and e2.
    q_coarse = [(0,), (1,)]
    copies = [((0,),0),((0,),1),((1,),0)]
    def split_leq(u,v):
        return (u[0] != v[0] and leq(u[0],v[0])) or (u[0] == v[0] and u[1]<=v[1])
    for u,v in product(copies,repeat=2):
        product_leq = leq(u[0],v[0]) and u[1]<=v[1]
        assert product_leq == (split_leq(u,v) and u[1]<=v[1])
    # Relative pair is triangle to two-edge star: one deleted edge + one triangle.
    split_completion = {"coarse_points":q_coarse,"refined_copies":copies,
                        "deleted_edge":[copies[1],copies[2]],"relative_boundary_matrix":[[1]],
                        "relative_integral_homology":"zero; free-edge triangle collapse"}
    output = {"status":"all assertions passed","arithmetic":"integer chain identities; exact Fraction risks/costs; F2 Betti ranks",
              "bounds":{"max_states":8,"max_tests":7},"totals":dict(totals),"families":rows,
              "same_final_topology_cost_pair":{"opens":16,"library_A":a,"library_B":b,"A_cost":exact_cost(a),"B_cost":exact_cost(b),"two_query_success_A":"1","two_query_success_B":"3/4"},
              "four_state_zigzag":zigzag,"split_completion_example":split_completion,
              "runtime_seconds":round(time.perf_counter()-started,4),"script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    target = Path(__file__).with_name("checks.json")
    target.write_text(json.dumps(output,indent=2),encoding="utf-8")
    print(json.dumps({"status":output["status"],"totals":output["totals"],"runtime_seconds":output["runtime_seconds"],"output":str(target)},indent=2))


if __name__ == "__main__":
    main()
