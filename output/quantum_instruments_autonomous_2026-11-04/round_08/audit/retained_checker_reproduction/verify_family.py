"""Exact finite checks of the all-equal family; no numerical optimization.

Budget fixed before execution: full inputs n=2..12 for n cyclic policies;
compressed exhaustive enumeration of all normalized correct trees n=2..4.
Only standard-library integer and Fraction arithmetic is used.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from pathlib import Path
import hashlib
import json
import time

P = Path(__file__).resolve().parent
assertions = 0


def check(test):
    global assertions
    assert bool(test)
    assertions += 1


def trace(order, x):
    """Actual ordered coordinate outcomes, stopping at the first mismatch."""
    first = (x >> order[0]) & 1
    path = []
    for bit in order:
        value = (x >> bit) & 1
        path.append((bit, value))
        if value != first:
            return 0, tuple(path)
    return 1, tuple(path)


def concrete_tree(order):
    def after_first(depth, first):
        if depth == len(order):
            return {'out': 1}
        children = [{'out': 0}, {'out': 0}]
        children[first] = after_first(depth + 1, first)
        return {'query': order[depth], 'zero': children[0], 'one': children[1]}
    return {'query': order[0], 'zero': after_first(1, 0),
            'one': after_first(1, 1)}


def explicit_trace(tree, x):
    path = []
    while 'query' in tree:
        bit = tree['query']
        b = (x >> bit) & 1
        path.append((bit, b))
        tree = tree['one' if b else 'zero']
    return tree['out'], tuple(path)


def cyclic_check(n):
    full = (1 << n) - 1
    support = sorted({1 << i for i in range(n)} |
                     {full ^ (1 << i) for i in range(n)})
    size = len(support)
    check(size == (2 if n == 2 else 2 * n))
    orders = [tuple((r + j) % n for j in range(n)) for r in range(n)]
    expected_lambda = F(n + 2, 2 * n * n)
    leaf_counts = []
    sample_trees = []
    input_evaluations = 0
    for order in orders:
        groups = {}
        for x in range(full + 1):
            y, path = trace(order, x)
            input_evaluations += 1
            check(y == int(x in (0, full)))
            check(len(path) <= n and len({i for i, b in path}) == len(path))
            groups.setdefault((y, path), []).append(x)
        check(sum(y == 0 for y, path in groups) == 2 * (n - 1))
        check(sum(y == 1 for y, path in groups) == 2)
        masses = Counter(trace(order, x)[1] for x in support)
        check(sum(F(v * v, size * size) for v in masses.values()) == expected_lambda)
        check(sorted(masses.values()) == ([1, 1] if n == 2 else
                                         [1] * (2 * (n - 2)) + [2, 2]))
        leaf_counts.append(masses)
        if n == 4:
            tree = concrete_tree(order)
            for x in range(full + 1):
                check(explicit_trace(tree, x) == trace(order, x))
            sample_trees.append({'weight': '1/4', 'query_order': order, 'tree': tree})

    values = {}
    cut_histogram = Counter()
    for x in range(1, full):
        actual = sum((F(masses[trace(order, x)[1]], size)
                      for order, masses in zip(orders, leaf_counts)), F(0)) / n
        cuts = sum(((x >> i) & 1) != ((x >> ((i + 1) % n)) & 1)
                   for i in range(n))
        check(cuts >= 2 and cuts % 2 == 0)
        expected = F(n + cuts, 2 * n * n)
        check(actual == expected)
        check(actual >= expected_lambda)
        if x in support:
            check(actual == expected_lambda)
        values[x] = actual
        cut_histogram[cuts] += 1
    check(sum((values[x] for x in support), F(0)) / size == expected_lambda)
    for cuts, count in cut_histogram.items():
        check(count == 2 * comb(n, cuts))
    check(expected_lambda <= F(1, 2))
    det = 2 - F(1, n - 1)
    randomized = 2 - F(n + 2, n * n)
    check(det - randomized == F(n - 2, n * n * (n - 1)))
    if sample_trees:
        (P / 'CYCLIC_TREES_N4.json').write_text(json.dumps({
            'n': 4, 'predicate': '1 exactly on 0 and 15',
            'bit_order': 'x=sum_i 2^i x_i', 'trees': sample_trees}, indent=2) + '\n')
    return {'n': n, 'tree_count': n, 'orders': orders, 'weights': [str(F(1, n))] * n,
            'support': support, 'probability_per_support_input': str(F(1, size)),
            'zero_fiber_minimum': str(expected_lambda), 'one_fiber_minimum': '1/2',
            'deterministic_error': str(det), 'randomized_error': str(randomized),
            'gap': str(det - randomized), 'tree_input_evaluations': input_evaluations,
            'full_zero_fiber_KKT_rows': full - 1,
            'cut_histogram': dict(sorted(cut_histogram.items())),
            'Cq_by_cut_count': {d: str(F(n + d, 2 * n * n)) for d in cut_histogram},
            'sdp_certificate': {'gamma': str(expected_lambda),
                'b_0': str(expected_lambda), 'a_0(x)': '(n+cut_count(x))/(2*n^2)',
                'b_1': '1/2', 'a_1': ['1/2', '1/2'],
                'PSD_factor': '[I;q_y^T] C_y [I,q_y]'}}


def exhaustive_profiles(n):
    """Enumerate all tree outcomes by DP, never materializing policies.

    Each key is (zero leaves, one leaves, sum of squared support leaf counts).
    Values count all labeled normalized tree realizations with that key.
    Constant nodes may terminate OR split, so gratuitous refinement is included.
    """
    full = (1 << n) - 1
    support = {1 << i for i in range(n)} | {full ^ (1 << i) for i in range(n)}

    @lru_cache(None)
    def rec(mask, value):
        xs = [x for x in range(full + 1) if x & mask == value]
        labels = {int(x in (0, full)) for x in xs}
        out = Counter()
        if len(labels) == 1:
            y = next(iter(labels))
            energy = len(set(xs) & support)**2 if y == 0 else 0
            out[(int(y == 0), int(y == 1), energy)] += 1
        for bit in range(n):
            if mask & (1 << bit):
                continue
            a = rec(mask | (1 << bit), value)
            b = rec(mask | (1 << bit), value | (1 << bit))
            for ka, va in a.items():
                for kb, vb in b.items():
                    out[tuple(x + y for x, y in zip(ka, kb))] += va * vb
        return out

    entries = rec(0, 0)
    min_K = min(max(k0, k1) for k0, k1, score in entries)
    max_score = max(F(score, len(support)**2) for k0, k1, score in entries)
    check(min_K == 2 * (n - 1))
    check(max_score == F(n + 2, 2 * n * n))
    for k0, k1, score in entries:
        check(k0 >= 2 * (n - 1) and k1 == 2)
        check(F(score, len(support)**2) <= max_score)
    # Independent closed count via AND/OR subproblem tree counts.
    shapes = [1]
    for m in range(1, n + 1):
        shapes.append(1 + m * shapes[m - 1]**2)
    and_trees = 1
    for m in range(1, n):
        and_trees *= m * shapes[m - 1]
    check(sum(entries.values()) == n * and_trees**2)
    return {'n': n, 'memoized_subcubes': rec.cache_info().currsize,
            'all_normalized_shapes': shapes[n],
            'correct_tree_realizations_counted': sum(entries.values()),
            'minimum_K': min_K, 'maximum_adversarial_energy': str(max_score),
            'profiles': [{'zero_leaves': k0, 'one_leaves': k1,
                          'support_squared_count_sum': score, 'tree_realizations': count}
                         for (k0, k1, score), count in sorted(entries.items())]}


started = time.monotonic()
family = [cyclic_check(n) for n in range(2, 13)]
enumeration = [exhaustive_profiles(n) for n in range(2, 5)]
result = {'status': 'PASS', 'assertions': assertions, 'arithmetic': 'exact Fraction/integer',
          'budget_and_actual': 'all inputs for n=2..12, n cyclic policies each; compressed exhaustive trees n=2..4',
          'tree_input_evaluations': sum(v['tree_input_evaluations'] for v in family),
          'full_zero_fiber_KKT_rows': sum(v['full_zero_fiber_KKT_rows'] for v in family),
          'family': family, 'exhaustive_enumeration': enumeration,
          'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'elapsed_seconds': time.monotonic() - started,
          'limits': 'Finite checks support the general proof; no floating optimization, factorial policy list, or formal proof checker.'}
(P / 'family_results.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k: v for k, v in result.items() if k not in ('family', 'exhaustive_enumeration')}, indent=2))
print('Exhaustive (n, correct trees, minimum K):',
      [(v['n'], v['correct_tree_realizations_counted'], v['minimum_K']) for v in enumeration])
