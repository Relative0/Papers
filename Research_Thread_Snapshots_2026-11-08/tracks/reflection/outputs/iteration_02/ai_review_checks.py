"""Independent exact policy enumeration for iteration 2. Standard library only."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json


def policies(depth):
    result = [('stop', 0), ('stop', 1)]
    if depth:
        smaller = policies(depth-1)
        result += [('probe', left, right) for left, right in product(smaller, repeat=2)]
    return result


def episode(policy, th, n1, n2, shock, reveal):
    cur, count = policy, 0
    for noise in (n1, n2):
        if cur[0] == 'stop':
            break
        count += 1
        cur = cur[1 + (th ^ noise)]
    assert cur[0] == 'stop'
    prediction = cur[1]
    th1 = th ^ shock
    action = th1 ^ (prediction if reveal else 0)
    return int(action == prediction), count


def bern(bit, p):
    return p if bit else 1-p


def exact(policy, eps, s, lam):
    hit = n = Q(0)
    for th, n1, n2, d, e in product((0, 1), repeat=5):
        mass = bern(th, Q(1, 4))*bern(n1, eps)*bern(n2, eps)*bern(d, s)*bern(e, lam)
        success, count = episode(policy, th, n1, n2, d, e)
        hit += mass*success
        n += mass*count
    return hit, n


def formula(eps, s, lam, cost):
    alpha = (1-lam)*abs(1-2*s)
    baseline = (1-lam)*(Q(1, 2)+abs(1-2*s)/4)+lam*(Q(3, 4)-s/2)
    if eps == Q(1, 4):
        improvement = max(Q(0), 3*alpha/32-11*cost/8)
    else:
        improvement = max(Q(0), 3*alpha/16-cost, 111*alpha/512-41*cost/32)
    return baseline + improvement


def adversary_before_P_E(q0, lam):
    return min(lam+(1-lam)*q0, (1-lam)*(1-q0))


def main():
    ps = policies(2)
    assert len(ps) == 38
    records = []
    checked = 0
    for eps in (Q(1, 4), Q(1, 16)):
        for s, lam in product((Q(0), Q(1, 4), Q(1, 2), Q(3, 4), Q(1)), repeat=2):
            alpha = (1-lam)*abs(1-2*s)
            costs = {Q(0), Q(1, 100), Q(1, 4), 3*alpha/44,
                     5*alpha/48, 3*alpha/16}
            costs |= {max(Q(0), c-Q(1, 10000)) for c in tuple(costs)}
            costs |= {c+Q(1, 10000) for c in tuple(costs)}
            values = [exact(p, eps, s, lam) for p in ps]
            for c in sorted(costs):
                brute = max(hit-c*n for hit, n in values)
                expected = formula(eps, s, lam, c)
                assert brute == expected, (eps, s, lam, c, brute, expected)
                checked += 1
        adaptive = ('probe', ('stop', 0), ('probe', ('stop', 0), ('stop', 1)))
        hit, n = exact(adaptive, eps, Q(0), Q(0))
        records.append({'epsilon': str(eps), 'adaptive_error': str(1-hit),
                        'expected_probes': str(n)})
    adversarial = []
    for lam in (Q(0), Q(1, 4), Q(1, 2), Q(3, 4), Q(1)):
        qstar = (1-2*lam)/(2*(1-lam)) if lam < Q(1, 2) else Q(0)
        exact_v = min(Q(1, 2), 1-lam)
        assert adversary_before_P_E(qstar, lam) == exact_v
        for j in range(101):
            assert adversary_before_P_E(Q(j, 100), lam) <= exact_v
        # Adversary sees E, but not P: independently chooses theta in each E branch.
        sees_E = max(min((1-lam)*Q(j, 100), (1-lam)*(1-Q(j, 100)))
                     for j in range(101))
        assert sees_E == (1-lam)/2
        # Adversary sees P, not E: P=0 can always be defeated; P=1 incurs min.
        sees_P = max((1-Q(j, 100))*min(lam, 1-lam) for j in range(101))
        assert sees_P == min(lam, 1-lam)
        adversarial.append({'lambda': str(lam), 'sees_neither': str(exact_v),
                            'q0_optimal': str(qstar), 'sees_E_only': str(sees_E),
                            'sees_P_only': str(sees_P), 'sees_both': '0'})
    result = {'status': 'all independent exact assertions passed',
              'deterministic_common_policies': len(ps), 'frontier_parameter_cases': checked,
              'adaptive_examples': records, 'adversarial_timing': adversarial}
    Path(__file__).with_name('review_checks.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
