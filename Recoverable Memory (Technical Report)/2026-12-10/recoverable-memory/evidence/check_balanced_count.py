"""Global Burnside count of five balanced parity pairs, independent of geometry representatives."""
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from math import factorial
from pathlib import Path
import json


def vertex_class(p):
    seen = set()
    lengths = []
    for start in range(len(p)):
        if start in seen:
            continue
        v, length = start, 0
        while v not in seen:
            seen.add(v)
            v, length = p[v], length + 1
        lengths.append(length)
    return tuple(sorted(lengths))


orders = tuple(permutations(range(3)))
even = [sum(o[i] > o[j] for i, j in combinations(range(3), 2)) % 2 == 0 for o in orders]


@cache
def balanced_patterns(pairs):
    # Each orientation has a multiplicity, with total pairs in each parity class.
    triples = [(a, b, pairs - a - b) for a in range(pairs + 1) for b in range(pairs - a + 1)]
    result = []
    for positives, negatives in product(triples, repeat=2):
        pos, neg = iter(positives), iter(negatives)
        result.append(tuple(next(pos) if sign else next(neg) for sign in even))
    return tuple(result)


@cache
def fixed_patterns(pairs, order_map):
    return sum(all(pattern[i] == pattern[j] for i, j in enumerate(order_map))
               for pattern in balanced_patterns(pairs))


def fixed_configurations(vertex_map, role_map, budget):
    remaining = set(combinations(range(len(vertex_map)), 3))
    ways = Counter({(0, 0): 1})
    while remaining:
        start = min(remaining)
        triangle, length = start, 0
        # Follow all ordered orientations around this orbit of underlying triangles.
        transported = [tuple(start[i] for i in o) for o in orders]
        while triangle in remaining:
            remaining.remove(triangle)
            transported = [tuple(vertex_map[t[role_map[i]]] for i in range(3)) for t in transported]
            triangle = tuple(sorted(transported[0]))
            length += 1
        assert triangle == start
        order_map = tuple(orders.index(tuple(start.index(v) for v in t)) for t in transported)
        expanded = Counter(ways)
        for (used, occupied), count in ways.items():
            for pairs in range(1, (budget - used) // length + 1):
                expanded[used + length * pairs, occupied + length] += count * fixed_patterns(pairs, order_map)
        ways = expanded
    return [ways[budget, t] for t in range(budget + 1)]


def orbit_counts(n, budget):
    classes = {}
    weights = Counter()
    for p in permutations(range(n)):
        key = vertex_class(p)
        classes.setdefault(key, p)
        weights[key] += 1
    sums = [0] * (budget + 1)
    for key, p in classes.items():
        for q in orders:
            fixed = fixed_configurations(p, q, budget)
            sums = [a + weights[key] * b for a, b in zip(sums, fixed)]
    denominator = factorial(n) * factorial(3)
    assert all(x % denominator == 0 for x in sums)
    return [x // denominator for x in sums]


def direct_three(budget):
    # Independent small control: on a single triangle, take literal orbit minima.
    actions = [tuple(orders.index(tuple(p[o[q[i]]] for i in range(3))) for o in orders)
               for p, q in product(orders, repeat=2)]
    return len({min(tuple(pattern[j] for j in act) for act in actions)
                for pattern in balanced_patterns(budget)})


if __name__ == '__main__':
    budget = 5
    totals = {n: orbit_counts(n, budget) for n in range(3, 8)}
    assert totals[3] == [0, direct_three(budget), 0, 0, 0, 0]
    # Inclusion of a sixth point into seven establishes a bijection onto
    # orbits with at least one unused point: remove any unused point.
    full = [a - b for a, b in zip(totals[7], totals[6])]
    assert full == [0, 0, 0, 3265, 96057, 468132]
    print(json.dumps({'pairs': budget, 'orbits_by_occupied_triangles': totals,
                      'seven_points_all_used': full, 'total': sum(full)}, indent=2))
