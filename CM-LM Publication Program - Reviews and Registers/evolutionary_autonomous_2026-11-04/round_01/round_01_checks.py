"""Exact boundary regressions for the audited note; standard library only.

Finite checks are not proofs of convergence or historical novelty.
Writes only round_01_checks.json beside this script.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

C = F(1, 2)
counts = Counter()


def check(group, condition):
    if not condition:
        raise AssertionError(group)
    counts[group] += 1


def ordinal(x, y, knots):
    for lo, hi in zip(knots, knots[1:]):
        if lo <= x <= hi and lo <= y <= hi:
            return lo + (x-lo)*(y-lo)/(hi-lo)
    return min(x, y)


def gate(b):
    return lambda x, y: ordinal(x, y, (F(0), C, b, F(1)))


def split(x, y):
    return ordinal(x, y, (F(0), C, F(1)))


def q(x):
    if x == C:
        raise ValueError('strict cut is undefined at 1/2')
    return int(x > C)


def in_domain(x, e):
    return x <= 1-e or x >= e


# The normalization repair is visible already in an identity and one gate.
x = F(3, 4)
m = 2*abs(x-C)
check('normalization', abs(x-C) == m/2 and abs(x-C) < m)
y = split(x, x)
check('normalization', y == F(5, 8))
check('normalization', 2*abs(y-C) == m*m)
check('normalization', abs(y-C) == m*m/2 and abs(y-C) < m*m)

# Persistent process disturbance: the last clipped drop can be less than eta.
eta = F(2, 5)
xs = [F(3, 5)]
for _ in range(3):
    xs.append(max(F(0), min(xs[-1], xs[-1])-eta))
check('clipped_disturbance', xs == [F(3, 5), F(1, 5), F(0), F(0)])
check('clipped_disturbance', xs[1]-xs[2] < eta)
for t, value in enumerate(xs):
    check('clipped_disturbance', value <= max(F(0), xs[0]-t*eta))

# State-dependent selection: branchwise exactness is not combined closure.
def selected(x):
    return x if x > F(3, 4) else 1-x

u, v = F(9, 10), F(3, 5)
check('hidden_selector', q(u) == q(v) == 1)
check('hidden_selector', selected(u) == F(9, 10) and selected(v) == F(2, 5))
check('hidden_selector', q(selected(u)) != q(selected(v)))
for e in (F(3, 5), F(7, 10), F(4, 5), F(1)):
    for x in (F(i, 20) for i in range(21)):
        if in_domain(x, e):
            check('selector_margin_preserved', in_domain(selected(x), e))

try:
    q(C)
except ValueError:
    check('tie_convention', True)
else:
    raise AssertionError('tie_convention')

# A positive COMMON barrier: both laws have a knot at 13/20.
e = F(13, 20)
libraries = [(F(0), C, e, F(7, 10), F(1)),
             (F(0), C, e, F(4, 5), F(1))]
grid = sorted({F(i, 20) for i in range(21)} | {1-e, e})
domain = [x for x in grid if in_domain(x, e)]
for knots in libraries:
    check('positive_common_barrier', ordinal(e, e, knots) == e)
    for x, y in product(domain, repeat=2):
        t = ordinal(x, y, knots)
        s = 1-ordinal(1-x, 1-y, knots)
        check('positive_common_barrier', in_domain(t, e) and in_domain(s, e))
        check('positive_common_barrier_bits', q(t) == (q(x) & q(y)) and
              q(s) == (q(x) | q(y)))

# Endpoint a=1: the generator semantics is exactly Boolean on {0,1}.
for op in (split, gate(F(7, 10)), gate(F(4, 5))):
    for x, y in product((F(0), F(1)), repeat=2):
        check('endpoint_a_one', op(x, y) == min(x, y) and abs(op(x, y)-C) == C)

# Cyclic sharpness witness crosses both individually invariant barriers.
ops = (gate(F(7, 10)), gate(F(4, 5)))
a = F(9, 10)
x = a
cycle = []
for t in range(10):
    nxt = ops[t % 2](x, x)
    check('cyclic_witness', C < nxt <= x)
    cycle.append(nxt)
    x = nxt
check('cyclic_witness', cycle[-1] < F(7, 10))

# Finite greedy envelope agrees with enumeration of every length <=6 schedule.
greedy = a
for length in range(1, 7):
    greedy = min(op(greedy, greedy) for op in ops)
    endpoints = []
    for schedule in product(range(2), repeat=length):
        x = a
        for j in schedule:
            x = ops[j](x, x)
        endpoints.append(x)
    check('greedy_vs_all_finite_schedules', greedy == min(endpoints))

# Fairness is needed for the convergence conclusion, not the margin bound.
# Arbitrarily long identity prefixes can be followed by any fair tail.
for delay in (0, 1, 3, 10, 100):
    x = a
    for _ in range(delay):
        x = min(x, x)
    check('delayed_fair_tail', x == a)
    check('delayed_fair_tail', C < split(x, x) < x)
check('class_not_network_optimum', a-C > 0 and min(a, a) == a)

# Discontinuous abstract scalar map: strictness/monotonicity do not fix limit.
d = F(3, 4)
def discontinuous(x):
    return (x+C)/2 if x <= d else (x+d)/2

grid = [C + F(i, 40) for i in range(17)]
for x in grid:
    check('continuity_needed', C <= discontinuous(x) <= x)
    if x > C:
        check('continuity_needed', C < discontinuous(x) < x)
for x, y in zip(grid, grid[1:]):
    check('continuity_needed', discontinuous(x) <= discontinuous(y))
x = a
for t in range(1, 13):
    x = discontinuous(x)
    check('discontinuous_closed_form', x == d+(a-d)/2**t and x > d)
check('continuity_needed', discontinuous(d) != d)

# Closure obstruction uses only exact one-step rational arithmetic here.
def evolution(z):
    x, y = z
    return (y*y, x)

z1, z2 = (F(3, 5), F(3, 5)), (F(3, 5), F(9, 10))
check('polynomial_nonclosure', tuple(map(q, z1)) == tuple(map(q, z2)))
check('polynomial_nonclosure', tuple(map(q, evolution(z1))) !=
      tuple(map(q, evolution(z2))))

receipt = {
    'status': 'PASS',
    'assertions': sum(counts.values()),
    'groups': dict(counts),
    'cyclic_witness_after_10_below_0_7': cycle[-1] < F(7, 10),
    'scope': 'Exact finite regressions only. Infinite-time claims are proved in successor_note.tex.',
}
Path(__file__).with_suffix('.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
print(json.dumps(receipt, indent=2))
