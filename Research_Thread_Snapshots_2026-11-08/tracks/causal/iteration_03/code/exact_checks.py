"""Finite, deterministic reset/port checks. Standard library only; no original writes."""
from pathlib import Path
from functools import lru_cache
from itertools import combinations, permutations, product
from collections import defaultdict
from fractions import Fraction
import json, time

ROOT = Path(__file__).resolve().parents[1]
PERMS = tuple(permutations((4, 2, 1)))

def ports(f, g, x):
    return ((f >> (x >> 1)) & 1, (g >> (x & 3)) & 1)

def partitions(n):
    if n == 0:
        yield ()
        return
    def rec(v):
        if len(v) == n:
            yield tuple(v)
        else:
            for j in range(max(v) + 2):
                yield from rec(v + [j])
    yield from rec([0])

def solve(f, g, support, labels, want_tree=False):
    lab = dict(zip(support, labels))
    @lru_cache(None)
    def feasible(S, reset):
        if len({lab[h] for h in S}) == 1:
            return ('restore_remaining_then_report', lab[S[0]])
        blocks = defaultdict(list)
        for h in S:
            blocks[ports(f, g, h & ~reset)].append(h)
        if len(blocks) > 1:
            children = {z: feasible(tuple(b), reset) for z, b in blocks.items()}
            return ('probe_both', children) if all(children.values()) else None
        for bit in (4, 2, 1):
            if not reset & bit:
                child = feasible(S, reset | bit)
                if child:
                    return ('repair', bit, child)
        return None
    tree = feasible(tuple(support), 0)
    return tree if want_tree else tree is not None

def fixed_partitions(f, g, support):
    out = []
    for order in PERMS:
        signatures = {}
        for h in support:
            r = 0
            sig = [ports(f, g, h)]
            for bit in order:
                r |= bit
                sig.append(ports(f, g, h & ~r))
            signatures[h] = tuple(sig)
        out.append((order, signatures))
    return out

def fixed_works(signatures, support, labels):
    d = {}
    for h, label in zip(support, labels):
        z = signatures[h]
        if z in d and d[z] != label:
            return False
        d[z] = label
    return True

def series_checks():
    count = 0
    attainable = 0
    for n in range(1, 9):
        for S in combinations(range(8), n):
            fixed = fixed_partitions(1, 1, S)
            for labels in partitions(n):
                a = solve(1, 1, S, labels)
                b = any(fixed_works(sig, S, labels) for _, sig in fixed)
                D = [h for h in S if ports(1, 1, h) == (0, 0)]
                lab = dict(zip(S, labels))
                projected = any(all(lab[h] == lab[k] for h in D for k in D
                                    if h & ~bit == k & ~bit) for bit in (4, 2, 1))
                assert a == b == projected, (S, labels, a, b, projected)
                count += 1
                attainable += a
    return {'support_label_partition_cases': count, 'attainable': attainable,
            'ports': 'series/series (truth tables 1,1)',
            'method': 'complete reduced decision recursion; all 6 maximal fixed-order signatures; projection theorem'}

def search_relaxation():
    counts = {}
    # All ordered Boolean port tables on ab and bc. Binary labels up to complement.
    for n in range(2, 9):
        count = 0
        for f, g in product(range(16), repeat=2):
            for S in combinations(range(8), n):
                fixed = fixed_partitions(f, g, S)
                for tail in product((0, 1), repeat=n-1):
                    if not any(tail):
                        continue
                    labels = (0,) + tail
                    count += 1
                    if any(fixed_works(sig, S, labels) for _, sig in fixed):
                        continue
                    tree = solve(f, g, S, labels, True)
                    if tree:
                        counts[n] = count
                        return {'counts_by_support_size': counts, 'f': f, 'g': g,
                                'support': S, 'labels': labels, 'tree_repr': repr(tree),
                                'minimality': 'binary labels within 3-bit state and all ordered local Boolean ports; lower sizes exhausted',
                                'fixed_collisions': [ {'order': p, 'pairs': [(h,k) for h,l in zip(S,labels) for k,m in zip(S,labels) if h<k and l!=m and sig[h]==sig[k]]} for p,sig in fixed]}
        counts[n] = count
    return {'counts_by_support_size': counts, 'no_separation': True}

def cost_value(S, labels, weights, costs, order=None, exact=True):
    """Separate single-probe Bellman solver, allowing arbitrary safe order skips.
    A jump past an index is allowed even if unhealthy: such a branch then fails
    the final restoration constraint. No free maximal observation in this solver.
    """
    lab, wt = dict(zip(S, labels)), dict(zip(S, weights))
    @lru_cache(None)
    def value(B, reset, last):
        if all(h & ~reset == 0 for h in B) and (not exact or len({lab[h] for h in B}) == 1):
            return Fraction(0)
        vals = []
        total = sum(wt[h] for h in B)
        for port in range(2):
            groups = defaultdict(list)
            for h in B:
                groups[ports(1, 7, h & ~reset)[port]].append(h)
            if len(groups) == 1:
                continue
            children = [(tuple(g), value(tuple(g), reset, last)) for g in groups.values()]
            if all(v is not None for _, v in children):
                vals.append(costs[3+port] + sum(sum(wt[h] for h in g) / total * v for g,v in children))
        for j, bit in enumerate((4, 2, 1)):
            if reset & bit:
                continue
            idx = order.index(bit) if order else -1
            if order and idx <= last:
                continue
            v = value(B, reset | bit, idx)
            if v is not None:
                vals.append(costs[j] + v)
        return min(vals) if vals else None
    return value(tuple(S), 0, -1)

def witness_checks():
    S, labels = (3, 4, 6, 7), (0, 0, 1, 1)
    fixed = fixed_partitions(1, 7, S)
    assert solve(1, 7, S, labels)
    rows = []
    for p, sig in fixed:
        assert not fixed_works(sig, S, labels)
        groups = defaultdict(list)
        for h,l in zip(S, labels):
            groups[sig[h]].append(l)
        error = sum(min(b.count(0),b.count(1)) for b in groups.values()) * Fraction(1,4)
        assert error == Fraction(1,4)
        rows.append({'order': p, 'uniform_bayes_error': str(error),
                     'opposite_label_collisions': [(format(h,'03b'),format(k,'03b')) for h,l in zip(S,labels) for k,m in zip(S,labels) if h<k and l!=m and sig[h]==sig[k]]})
    cases = 0
    for raw in [(1,1,1,1),(1,2,3,4),(7,1,3,2),(1,5,1,9)]:
        weights = tuple(Fraction(x, sum(raw)) for x in raw)
        for c in [(1,1,1,1,1),(1,2,3,2,1),(3,1,2,1,4),(2,3,1,5,2)]:
            costs = tuple(map(Fraction,c))
            expected = costs[3]+costs[4]+sum(w * sum(costs[j] for j,bit in enumerate((4,2,1)) if h & bit) for h,w in zip(S,weights))
            assert cost_value(S,labels,weights,costs) == expected
            for p in PERMS:
                assert cost_value(S,labels,weights,costs,p) is None
            cases += 1
    uniform = (Fraction(1,4),)*4
    unit = (Fraction(1),)*5
    assert cost_value(S,labels,uniform,unit,exact=False) == 3
    for p in PERMS:
        assert cost_value(S,labels,uniform,unit,p,False) == 3
    return {'support': [format(h,'03b') for h in S], 'label': 'a_origin*b_origin',
            'ports': ['(1-a)*(1-b)', '1-b*c'], 'fixed_order_rows': rows,
            'positive_prior_cost_cases': cases, 'adaptive_unit_exact_cost': '4',
            'restore_only_unit_cost_both_policy_classes': '3',
            'fixed_exact_cost': 'infeasible (not a runtime ratio)',
            'all_fixed_best_bayes_error': '1/4'}

if __name__ == '__main__':
    t = time.monotonic()
    result = {'series': series_checks(), 'relaxation_search': search_relaxation(),
              'overlapping_parallel_witness': witness_checks()}
    result['seconds'] = time.monotonic() - t
    (ROOT / 'checks' / 'exact-results.json').write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))
