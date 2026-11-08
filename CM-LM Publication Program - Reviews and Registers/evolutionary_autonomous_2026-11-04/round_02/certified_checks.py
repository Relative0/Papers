"""Exact/rigorous interval computations for basin_note.tex; Python stdlib only.

All decisions use Fraction or outward-rounded dyadic intervals. Decimal strings
are outward bounds for display. Finite checks do not prove continuum claims.
Writes certified_results.json beside this file; no other artifacts are touched.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

ALPHA, BETA = F(2, 5), F(3, 5)
counts = Counter()


def check(group, truth):
    if not truth:
        raise AssertionError(group)
    counts[group] += 1


def conjunction(r, s, q):
    lo, hi = min(r, s), max(r, s)
    if hi <= q:
        return r*s/q
    if lo >= q:
        return q+(r-q)*(s-q)/(1-q)
    return lo


def step(r, s, q=None):
    first = (min(conjunction(r, s, ALPHA), conjunction(r, s, BETA))
             if q is None else conjunction(r, s, q))
    return first, r+s-r*s


def zero_bound(s):
    return (BETA-s)**2/(2*BETA*(1-s))


def floor_grid(x, scale):
    return F(x.numerator*scale//x.denominator, scale)


def ceil_grid(x, scale):
    return F(-((-x.numerator*scale)//x.denominator), scale)


def enclose(r, s, bits=160):
    scale = 1 << bits
    return (floor_grid(r, scale), ceil_grid(r, scale),
            floor_grid(s, scale), ceil_grid(s, scale))


def interval_step(box, bits=160, q=None):
    rl, ru, sl, su = box
    lower = step(rl, sl, q)
    upper = step(ru, su, q)
    scale = 1 << bits
    out = (floor_grid(lower[0], scale), ceil_grid(upper[0], scale),
           floor_grid(lower[1], scale), ceil_grid(upper[1], scale))
    assert 0 <= out[0] <= out[1] <= 1 and 0 <= out[2] <= out[3] <= 1
    return out


def classify(r, s, max_steps=2048, bits=160):
    box = enclose(r, s, bits)
    for t in range(max_steps+1):
        rl, ru, sl, su = box
        if sl >= BETA:
            return 'POSITIVE', t, box
        if su < BETA and ru <= zero_bound(su):
            return 'ZERO', t, box
        box = interval_step(box, bits)
    return 'UNRESOLVED', max_steps, box


def outward_decimal(x, places, upper=False):
    scale = 10**places
    n = (ceil_grid(x, scale) if upper else floor_grid(x, scale))*scale
    n = n.numerator
    return str(n//scale)+'.'+str(n % scale).zfill(places)


def bounds_record(lower, upper, places=12):
    return {'lower_fraction': str(lower), 'upper_fraction': str(upper),
            'lower_decimal': outward_decimal(lower, places),
            'upper_decimal': outward_decimal(upper, places, True),
            'width_fraction': str(upper-lower)}


def boundary_bracket(s, tolerance=F(1, 100000)):
    lower, upper = zero_bound(s), 2*zero_bound(s)
    lower_evidence, upper_evidence = 'analytic A(s)', 'analytic B(s)=2A(s)'
    rounds = 0
    while upper-lower > tolerance:
        p1, p2 = (2*lower+upper)/3, (lower+2*upper)/3
        classified = []
        # Both points cannot be critical. Increasing work/precision refines
        # certificates, rather than assigning a phase by a long finite orbit.
        for limit, bits in ((128, 128), (512, 160), (2048, 192), (8192, 256)):
            classified = [(p, *classify(p, s, limit, bits)[:2]) for p in (p1, p2)]
            if any(status != 'UNRESOLVED' for _, status, _ in classified):
                break
        if all(status == 'UNRESOLVED' for _, status, _ in classified):
            raise RuntimeError('Bounded implementation exhausted its work limit; no phase assigned')
        for p, status, t in classified:
            if status == 'ZERO' and p > lower:
                lower, lower_evidence = p, 'directed-interval ZERO at step '+str(t)
            elif status == 'POSITIVE' and p < upper:
                upper, upper_evidence = p, 'directed-interval escape at step '+str(t)
        assert lower < upper
        rounds += 1
    return {'s': str(s), 'original_y': str((1+s)/2),
            'phi_bracket': bounds_record(lower, upper),
            'original_x_boundary_bracket': bounds_record((1+lower)/2, (1+upper)/2),
            'lower_evidence': lower_evidence, 'upper_evidence': upper_evidence,
            'trisection_rounds': rounds}


def margin_bracket(r, s, tolerance=F(1, 10**12), bits=192, max_steps=4096):
    box = enclose(r, s, bits)
    for t in range(max_steps+1):
        rl, ru, sl, su = box
        if su < BETA and ru <= zero_bound(su):
            return {'status': 'ZERO', 'steps': t, 'margin': bounds_record(F(0), F(0))}
        if sl >= BETA:
            if ru <= ALPHA:
                lower, upper = rl/2, ru/2
            elif rl >= ALPHA:
                # Outward interval bound: do not assume the tail expression
                # is monotone in r near the escape section.
                lower = max(ALPHA, rl-(ru-ALPHA)*(1-sl)/(BETA*ALPHA))/2
                upper = ru/2
            else:
                lower, upper = rl/2, ru/2
            if upper-lower <= tolerance:
                return {'status': 'POSITIVE', 'steps': t,
                        'margin': bounds_record(lower, upper)}
        box = interval_step(box, bits)
    return {'status': 'UNRESOLVED', 'steps': max_steps}


def run():
    grid = [F(i, 10) for i in range(1, 11)]
    # Direct algebra checks of order, domination, low mode, and escape mode.
    for r, s in product(grid, repeat=2):
        rg, sg = step(r, s)
        check('coordinate_bounds', 0 < rg <= min(r, s) <= max(r, s) <= sg <= 1)
        for q in (ALPHA, BETA):
            rq, sq = step(r, s, q)
            check('single_step_envelope', rg <= rq and sg == sq)
            check('sum_nondecrease', rq+sq >= r+s)
        if r+s < BETA:
            check('unique_low_mode', conjunction(r, s, BETA) < conjunction(r, s, ALPHA))
        if s >= BETA:
            check('post_escape_mode', rg == conjunction(r, s, ALPHA))
    for s in [F(i, 50) for i in range(1, 30)]:
        d = BETA-s
        r = zero_bound(s)
        rp, sp = step(r, s)
        dp = BETA-sp
        difference = d**4*(1+BETA-d)/(8*BETA**3*(ALPHA+d)*(ALPHA+d-d*d/(2*BETA)))
        check('rational_invariant_identity', zero_bound(sp)-rp == difference > 0)
        check('rational_inner_outer', 0 < r < 2*r < BETA-s)

    # Exact path containment verifies directed rounding independently of phase tests.
    for initial in ((F(1, 5), F(1, 5)), (F(1, 4), F(1, 4)),
                    (F(4, 5), F(4, 5)), (F(1, 100), F(59, 100))):
        r, s = initial
        box = enclose(r, s, 96)
        for _ in range(8):
            r, s = step(r, s)
            box = interval_step(box, 96)
            check('directed_interval_contains_exact', box[0] <= r <= box[1] and box[2] <= s <= box[3])

    # Exact fixed-floor example, computed before consulting the independent receipt.
    r = s = F(1, 4)
    for t in range(13):
        if s >= BETA and r <= ALPHA:
            exact_example = {'original_initial': ['5/8', '5/8'], 'escape_step': t,
                             'normalized_fixed_r': str(r), 'sharp_margin_fraction': str(r/2),
                             'sharp_margin_display': bounds_record(r/2, r/2)}
            for q in (ALPHA, BETA):
                check('exact_freezing', step(r, s, q)[0] == r)
            break
        r, s = step(r, s)
    else:
        raise AssertionError('exact example failed to escape/freeze')

    # A certified eventually alternating fair zero trajectory from (3/5,3/5).
    box = enclose(F(1, 5), F(1, 5), 160)
    for t in range(1000):
        ru, su = box[1], box[3]
        cap = (su+BETA)/2
        if su < BETA and 2*ru/(1-cap/BETA) < cap-su:
            fair_zero = {'original_initial': ['3/5', '3/5'], 'beta_prefix_length': t,
                         'cap_fraction': str(cap),
                         'tail': 'beta,alpha repeated forever',
                         'certificate': '2*r_upper/(1-cap/beta)<cap-s_upper; theorem proves zero'}
            check('eventually_alternating_zero', True)
            break
        box = interval_step(box, 160, BETA)
    else:
        raise AssertionError('fair zero certificate not found')

    examples = []
    for x, y in ((F(3, 5), F(3, 5)), (F(5, 8), F(5, 8)),
                 (F(9, 10), F(9, 10)), (F(1), F(3, 5)), (F(1), F(1))):
        result = margin_bracket(2*x-1, 2*y-1)
        check('example_certified', result['status'] != 'UNRESOLVED')
        examples.append({'original_initial': [str(x), str(y)], **result})

    boundaries = [boundary_bracket(F(i, 10)) for i in range(1, 6)]
    for row in boundaries:
        check('boundary_tolerance', F(row['phi_bracket']['width_fraction']) <= F(1, 100000))

    results = {'status': 'PASS', 'assertions': sum(counts.values()), 'groups': dict(counts),
               'exact_freeze_example': exact_example, 'fair_zero_witness': fair_zero,
               'certified_margin_examples': examples, 'certified_boundary_brackets': boundaries,
               'arithmetic': 'Fraction plus outward dyadic rounding, no float phase decisions',
               'limits': 'Finite checks complement the proofs. No boundary point classified by a finite time-out. No continuum claim inferred from a finite grid.'}
    Path(__file__).with_name('certified_results.json').write_text(json.dumps(results, indent=2)+'\n', encoding='utf-8')
    print('PASS:', results['assertions'], 'checks')
    print('Exact freeze margin:', exact_example['sharp_margin_display'])
    for row in examples:
        print('Margin',row['original_initial'], row['status'], row.get('margin'))
    for row in boundaries:
        bounds = row['phi_bracket']
        print('phi('+row['s']+') in', bounds['lower_decimal'], bounds['upper_decimal'])


if __name__ == '__main__':
    run()
