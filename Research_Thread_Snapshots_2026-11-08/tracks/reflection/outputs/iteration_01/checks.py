"""Exact, bounded CPU corroboration for typed self-prediction, iteration 1.

Python standard library only. Run: python checks.py
Writes checks.json beside this file; all calculations use integers/Fractions.
"""
from enum import Enum
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import json
import time


class Code(Enum):
    ZERO = (0, 0)
    COPY = (0, 1)
    NOT = (1, 0)
    ONE = (1, 1)


def evaluate(code, input_bit, public_message=None):
    assert isinstance(code, Code)
    assert input_bit in (0, 1)
    assert public_message in (None, 0, 1)
    return code.value[input_bit if public_message is None else public_message]


def partitions(items):
    if not items:
        yield ()
        return
    first, *rest = items
    for part in partitions(rest):
        yield ((first,),) + part
        for i in range(len(part)):
            yield part[:i] + ((first,) + part[i],) + part[i+1:]


def common_fix(maps, k):
    return tuple(a for a in range(k) if all(f[a] == a for f in maps))


def binary_information_check():
    maps = tuple(product(range(2), repeat=2))
    count = sealed = public = 0
    for part in partitions(list(range(4))):
        count += 1
        criterion = all(common_fix([maps[i] for i in cell], 2) for cell in part)
        brute = any(all(maps[i][pred[j]] == pred[j]
                        for j, cell in enumerate(part) for i in cell)
                    for pred in product(range(2), repeat=len(part)))
        assert bool(criterion) == brute
        public += brute
        for x in range(2):
            criterion_s = all(len({maps[i][x] for i in cell}) == 1 for cell in part)
            brute_s = any(all(maps[i][x] == pred[j]
                              for j, cell in enumerate(part) for i in cell)
                          for pred in product(range(2), repeat=len(part)))
            assert criterion_s == brute_s
            sealed += criterion_s
    return {'all_partitions_of_four_maps': count,
            'partitions_permitting_public_prediction_of_all_four': public,
            'sealed_partition_target_pairs_permitting_prediction': sealed}


def compositions(n, k):
    if k == 1:
        yield (n,)
    else:
        for i in range(n+1):
            for rest in compositions(n-i, k-1):
                yield (i,) + rest


def hit_floor(q, channel):
    # channel rows are labels; columns are leaked messages.
    return sum((min(q[a] * channel[a][l] for a in range(len(q)))
                for l in range(len(channel[0]))), F(0))


def brute_response_min(q, channel):
    k, messages = len(q), len(channel[0])
    return min(sum((q[answer[l]] * channel[answer[l]][l]
                    for l in range(messages)), F(0))
               for answer in product(range(k), repeat=messages))


def binary_optimum(channel):
    # Every breakpoint of this concave piecewise affine objective, exactly.
    candidates = {F(0), F(1)}
    for a, b in zip(*channel):
        if a + b:
            candidates.add(b / (a+b))
    return max((hit_floor((q, 1-q), channel), q) for q in candidates)


def leakage_checks():
    enumerated = 0
    for a, b in product(range(5), repeat=2):
        channel = ((F(a, 4), 1-F(a, 4)), (F(b, 4), 1-F(b, 4)))
        exact_value, _ = binary_optimum(channel)
        for n in range(17):
            q = (F(n, 16), 1-F(n, 16))
            value = hit_floor(q, channel)
            assert value == brute_response_min(q, channel)
            assert value <= exact_value
            enumerated += 1
    bsc = []
    for eta in (F(0), F(1, 8), F(1, 4), F(1, 3), F(1, 2)):
        w = ((1-eta, eta), (eta, 1-eta))
        value, _ = binary_optimum(w)
        assert value == eta
        bsc.append({'eta': str(eta), 'value': str(value)})
    erasures = []
    for k in (2, 3, 4):
        for lam in (F(0), F(1, 4), F(1, 2), F(1)):
            w = tuple(tuple([1-lam] + [lam if j == a else F(0) for j in range(k)])
                      for a in range(k))
            value = brute_response_min((F(1, k),)*k, w)
            assert value == (1-lam)/k
            for ns in compositions(6, k):
                assert hit_floor(tuple(F(n, 6) for n in ns), w) <= value
            erasures.append({'labels': k, 'reveal_probability': str(lam), 'value': str(value)})
    asymmetric = ((F(1), F(0)), (F(1, 2), F(1, 2)))
    value, q0 = binary_optimum(asymmetric)
    assert (value, q0) == (F(1, 3), F(1, 3))
    assert hit_floor((F(1, 2),)*2, asymmetric) == F(1, 4)
    dyadic = []
    for bits in range(1, 9):
        den = 2**bits
        best, n = max((hit_floor((F(n, den), 1-F(n, den)), asymmetric), n)
                      for n in range(den+1))
        assert best <= F(1, 3)
        dyadic.append({'fair_bits': bits, 'q0': str(F(n, den)), 'value': str(best)})
    pairwise = ((F(0), F(1, 2), F(1, 2)),
                (F(1, 2), F(0), F(1, 2)),
                (F(1, 2), F(1, 2), F(0)))
    for ns in compositions(8, 3):
        q = tuple(F(n, 8) for n in ns)
        assert hit_floor(q, pairwise) == brute_response_min(q, pairwise) == 0
    return {'binary_channel_prior_cases': enumerated, 'BSC': bsc, 'erasures': erasures,
            'asymmetric_optimum': {'q0': str(q0), 'value': str(value), 'uniform': '1/4'},
            'bounded_fair_bit_asymmetric': dyadic, 'pairwise_overlap_value': '0'}


def diagnostic_checks():
    @lru_cache(None)
    def depth(codes, public=True):
        if public and common_fix([c.value for c in codes], 2):
            return 0
        if not public and len(codes) == 1:
            return 0
        costs = []
        for x in (0, 1):
            children = [tuple(c for c in codes if evaluate(c, x) == y) for y in (0, 1)]
            if any(child == codes for child in children):
                continue
            costs.append(1 + max(depth(child, public) for child in children if child))
        return min(costs, default=float('inf'))
    c3 = (Code.ZERO, Code.COPY, Code.ONE)
    c4 = tuple(Code)
    assert depth(c3) == 1
    assert depth(c3, False) == 2
    assert depth(c4) == float('inf')
    assert depth(c4, False) == 2
    # Actual NOT, stale COPY: first probe rejects COPY but leaves two mechanisms.
    first = tuple(c for c in c4 if evaluate(c, 0) == evaluate(Code.NOT, 0))
    assert first == (Code.NOT, Code.ONE)
    assert Code.COPY not in first
    second = tuple(c for c in first if evaluate(c, 1) == evaluate(Code.NOT, 1))
    assert second == (Code.NOT,)
    assert evaluate(Code.COPY, 1) != evaluate(Code.NOT, 1)
    return {'C3_public_minimax_depth': 1, 'C3_full_code_minimax_depth': 2,
            'C4_public_minimax_depth': 'infinite', 'C4_full_code_minimax_depth': 2,
            'stale_COPY_actual_NOT_after_probe0': [c.name for c in first],
            'after_probe1': [c.name for c in second],
            'C3_uniform_no_probe_Bayes_error': '1/3', 'one_probe_Bayes_error': '0'}


def main():
    started = time.perf_counter()
    fixed = {}
    for k in (2, 3, 4):
        maps = tuple(product(range(k), repeat=k))
        good = sum(bool(common_fix([f], k)) for f in maps)
        assert good == k**k - (k-1)**k
        fixed[str(k)] = {'maps': len(maps), 'admitting_known_code_public_prediction': good}
    families = 0
    ternary_by_size = {}
    ternary = tuple(product(range(3), repeat=3))
    for n in (1, 2, 3):
        compatible = 0
        for family in combinations(ternary, n):
            compatible += bool(common_fix(family, 3))
            families += 1
        ternary_by_size[str(n)] = {'families': len(tuple(combinations(ternary, n))),
                                  'with_common_fixed_point': compatible}
    pairwise_only = ((0, 1, 0), (1, 1, 2), (0, 0, 2))
    assert all(common_fix(pair, 3) for pair in combinations(pairwise_only, 2))
    assert not common_fix(pairwise_only, 3)
    threshold = []
    for n in range(1, 41):
        residual = min(abs((1 if 2*i < n else 0) - F(i, n)) for i in range(n+1))
        assert residual == F((n+1)//2, n)
        threshold.append({'grid_denominator': n, 'minimum_residual': str(residual)})
    result = {'status': 'all assertions passed', 'arithmetic': 'exact integers and Fraction',
              'fixed_point_catalogues': fixed, 'ternary_families_size_at_most_3': families,
              'ternary_family_counts': ternary_by_size,
              'pairwise_public_compatible_not_jointly': [list(f) for f in pairwise_only],
              'binary_information': binary_information_check(),
              'leakage': leakage_checks(), 'diagnostics': diagnostic_checks(),
              'threshold': threshold}
    result['elapsed_seconds'] = round(time.perf_counter() - started, 4)
    out = Path(__file__).with_name('checks.json')
    out.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'threshold'}, indent=2))


if __name__ == '__main__':
    main()
