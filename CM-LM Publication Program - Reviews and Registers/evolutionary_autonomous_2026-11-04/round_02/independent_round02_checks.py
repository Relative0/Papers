"""Independent exact-arithmetic adversarial checks, not the author's verifier.

Derived without reading a round-02 candidate proof. Finite checks do not
establish convergence, infinite-horizon basin membership, or priority.
"""
from fractions import Fraction as F
from itertools import product
from collections import Counter
from pathlib import Path
import json

ALPHA, BETA = F(2, 5), F(3, 5)
counts = Counter()


def check(kind, condition):
    assert condition, kind
    counts[kind] += 1


def original_t(x, y, b):
    knots = (F(0), F(1, 2), b, F(1))
    for lo, hi in zip(knots, knots[1:]):
        if lo <= x <= hi and lo <= y <= hi:
            return lo+(x-lo)*(y-lo)/(hi-lo)
    return min(x, y)


def u(r, s, q):
    if max(r, s) <= q:
        return r*s/q
    if min(r, s) >= q:
        return q+(r-q)*(s-q)/(1-q)
    return min(r, s)


def step(z, q):
    r, s = z
    return u(r, s, q), r+s-r*s


def greedy(z):
    a, b = step(z, ALPHA), step(z, BETA)
    return min(a[0], b[0]), a[1]


def lower_zero(s):
    return (BETA-s)**2/(2*BETA*(1-s))


grid = [F(i, 10) for i in range(1, 11)]
for r, s, q in product(grid, grid, (ALPHA, BETA)):
    x, y, b = (r+1)/2, (s+1)/2, (q+1)/2
    t = original_t(x, y, b)
    conorm = 1-original_t(1-x, 1-y, b)
    check('normalization', 2*t-1 == u(r, s, q))
    check('shared_conorm', 2*conorm-1 == r+s-r*s)
    nxt = step((r, s), q)
    check('coordinate_monotonic_time', 0 < nxt[0] <= r and s <= nxt[1] <= 1)
    check('post_step_order', nxt[0] <= nxt[1])

# Comparison of the two gates: the sum selects a minimizer on the whole square.
for r, s in product(grid, repeat=2):
    q = BETA if r+s <= 1 else ALPHA
    check('sum_based_minimizer', step((r, s), q) == greedy((r, s)))

# Exhaust all schedules of length six for three qualitatively distinct points.
for z0 in ((F(1, 5), F(1, 5)), (F(1, 4), F(1, 4)),
           (F(4, 5), F(4, 5))):
    gz = z0
    for _ in range(6):
        gz = greedy(gz)
    for word in product((ALPHA, BETA), repeat=6):
        z = z0
        for q in word:
            z = step(z, q)
        check('all_six_step_schedule_dominance', gz[0] <= z[0] and gz[1] <= z[1])

# The rational nonescape certificate is checked at its boundary and inside it.
for s in (F(i, 100) for i in range(1, 60)):
    for factor in (F(1, 10), F(1, 2), F(1)):
        r = factor*lower_zero(s)
        nr, ns = greedy((r, s))
        check('zero_certificate_invariance', ns < BETA and nr <= lower_zero(ns))

# Crossing s>=beta gives an invariant positive barrier for either gate.
for r, s in product(grid, grid):
    if s < BETA:
        continue
    barrier = min(r, ALPHA)
    for q in (ALPHA, BETA):
        nr, ns = step((r, s), q)
        check('positive_escape_certificate', nr >= barrier and ns >= BETA)
        if r <= ALPHA:
            check('post_escape_exact_freeze', nr == r)

examples = []
for z0 in ((F(1, 5), F(1, 5)), (F(1, 4), F(1, 4))):
    z = z0
    result = None
    for t in range(12):
        r, s = z
        if s >= BETA:
            result = {'classification': 'positive', 'certificate_time': t,
                      'normalized_r': str(r), 's': str(s),
                      'sharp_original_margin': str(r/2),
                      'margin_decimal_display_only': float(r/2)}
            check('example_exact_freeze', r <= ALPHA)
            break
        if r <= lower_zero(s):
            result = {'classification': 'zero', 'certificate_time': t,
                      'r': str(r), 's': str(s),
                      'rational_zero_bound': str(lower_zero(s))}
            break
        z = greedy(z)
    assert result is not None
    result['initial_normalized'] = [str(v) for v in z0]
    result['initial_original'] = [str((v+1)/2) for v in z0]
    examples.append(result)

# A high-state example needs a limit bracket rather than claiming finite attainment.
z = (F(4, 5), F(4, 5))
for t in range(8):
    r, s = z
    w, v, excess = 1-ALPHA, 1-s, r-ALPHA
    lower = max(ALPHA, r-excess*v/(w*ALPHA))
    check('tail_lower_above_alpha', lower >= ALPHA)
    nz = greedy(z)
    check('tail_one_step_consistency', lower <= nz[0] <= r)
    z = nz
r, s = z
lower = max(ALPHA, r-(r-ALPHA)*(1-s)/((1-ALPHA)*ALPHA))
examples.append({'initial_original': ['9/10', '9/10'],
                 'classification': 'positive', 'tail_time': 8,
                 'original_margin_interval_decimal_display_only': [float(lower/2), float(r/2)],
                 'bracket_width_decimal_display_only': float((r-lower)/2)})

receipt = {'status': 'PASS', 'assertions': sum(counts.values()),
           'counts': dict(counts), 'examples': examples,
           'limits': 'Exact finite comparisons and rational certificates. Infinite-time implications require the separately supplied proofs; decimal values are display only.'}
Path(__file__).with_suffix('.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
print(json.dumps(receipt, indent=2))
