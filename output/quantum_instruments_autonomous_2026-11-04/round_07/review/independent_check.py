"""Independent exact, standard-library checks for supplementary round 07.

No compiler, numerical solver, external service, or factorial policy list.
Enumeration is function-blind and includes all normalized tree shapes for n<=4.
"""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
from pathlib import Path
import json


def formula(n):
    gamma = Fraction(n + 2, 2 * n * n)
    return {
        "gamma": str(gamma),
        "deterministic_error": str(2 - Fraction(1, n - 1)),
        "randomized_error": str(2 - 2 * gamma),
        "gap": str(Fraction(n - 2, n * n * (n - 1))),
    }


def extreme_support(n):
    top = (1 << n) - 1
    return {1 << i for i in range(n)} | {top ^ (1 << i) for i in range(n)}


def short_circuit(n, x, order):
    history = []
    first = None
    for coordinate in order:
        bit = (x >> coordinate) & 1
        history.append((coordinate, bit))
        if first is None:
            first = bit
        elif bit != first:
            return 0, tuple(history)
    return 1, tuple(history)


def check_cyclic(n):
    """Build actual leaves; evaluate Cq directly without a pair-kernel formula."""
    top = (1 << n) - 1
    support = extreme_support(n)
    q = Fraction(1, len(support))
    rows = {x: Fraction(0) for x in range(1, top)}
    profiles = []
    for start in range(n):
        order = tuple((start + j) % n for j in range(n))
        leaves = defaultdict(list)
        for x in range(1 << n):
            label, history = short_circuit(n, x, order)
            assert label == int(x in (0, top))
            assert len(history) <= n
            leaves[(label, history)].append(x)
        profile = Counter(label for label, _ in leaves)
        assert profile[0] == 2 * (n - 1)
        assert profile[1] == 2
        profiles.append([profile[0], profile[1]])
        for (label, _), members in leaves.items():
            if label == 0:
                mass = q * len(set(members) & support)
                for x in members:
                    rows[x] += mass / n
    gamma = Fraction(n + 2, 2 * n * n)
    equality_weights = Counter()
    for x, actual in rows.items():
        bits = [(x >> i) & 1 for i in range(n)]
        transitions = sum(bits[i] != bits[(i + 1) % n] for i in range(n))
        assert actual == Fraction(n + transitions, 2 * n * n)
        assert actual >= gamma
        if x in support:
            assert actual == gamma
        if actual == gamma:
            equality_weights[x.bit_count()] += 1
    assert sum(rows[x] * q for x in support) == gamma
    # The one-fiber is I_2: both all-constant assignments have singleton leaves.
    assert gamma <= Fraction(1, 2)
    return {
        "n": n,
        "number_of_trees": n,
        "support_size": len(support),
        "zero_input_rows_checked": len(rows),
        "profile_each_tree": profiles[0],
        "Cq_min": str(min(rows.values())),
        "Cq_max": str(max(rows.values())),
        "equality_rows_by_weight": dict(sorted(equality_weights.items())),
        **formula(n),
    }


def check_all_shapes(n):
    """Enumerate arbitrary shapes first, then reject non-exact trees.

    Coordinates can differ independently on the two children. Constant nodes
    are optionally expanded, so refinements after a mismatch are included.
    Cached subtrees have at most three remaining coordinates. At n=4 the root
    product is streamed, never retained as a list.
    """
    top = (1 << n) - 1
    ones = (1 << 0) | (1 << top)
    support = extreme_support(n)
    support_mask = sum(1 << x for x in support)
    denominator = len(support) ** 2

    def subcube(free, fixed):
        return sum(1 << x for x in range(1 << n) if (x & (top ^ free)) == fixed)

    @lru_cache(None)
    def subtrees(free, fixed):
        assert free.bit_count() <= 3
        return tuple(stream(free, fixed))

    def stream(free, fixed):
        yield (subcube(free, fixed),)
        for i in range(n):
            bit = 1 << i
            if free & bit:
                remaining = free ^ bit
                for left, right in product(
                    subtrees(remaining, fixed), subtrees(remaining, fixed | bit)
                ):
                    yield left + right

    all_count = 0
    exact_count = 0
    max_energy_numerator = -1
    min_zero_leaves = 1 << n
    saturating = 0
    leaf_profiles = Counter()
    for leaves in stream(top, 0):
        all_count += 1
        if any((leaf & ones) not in (0, leaf) for leaf in leaves):
            continue
        exact_count += 1
        zero_leaves = [leaf for leaf in leaves if (leaf & ones) == 0]
        one_leaves = [leaf for leaf in leaves if (leaf & ones) != 0]
        assert len(one_leaves) == 2
        assert all(leaf.bit_count() == 1 for leaf in one_leaves)
        energy_numerator = sum((leaf & support_mask).bit_count() ** 2 for leaf in zero_leaves)
        if energy_numerator > max_energy_numerator:
            max_energy_numerator = energy_numerator
            saturating = 1
        elif energy_numerator == max_energy_numerator:
            saturating += 1
        min_zero_leaves = min(min_zero_leaves, len(zero_leaves))
        leaf_profiles[len(zero_leaves)] += 1
    shape_count = 1
    for remaining in range(1, n + 1):
        shape_count = 1 + remaining * shape_count * shape_count
    assert all_count == shape_count
    assert min_zero_leaves == 2 * (n - 1)
    maximum = Fraction(max_energy_numerator, denominator)
    assert maximum == Fraction(n + 2, 2 * n * n)
    return {
        "n": n,
        "all_normalized_tree_shapes": all_count,
        "exact_tree_shapes": exact_count,
        "minimum_zero_leaves": min_zero_leaves,
        "maximum_extreme_witness_energy": str(maximum),
        "shapes_saturating_witness_bound": saturating,
        "exact_shapes_by_zero_leaf_count": dict(sorted(leaf_profiles.items())),
    }


def main():
    results = {
        "method": "Exact fractions; n cyclic actual trees; function-blind exhaustive shape enumeration.",
        "cyclic_construction": [check_cyclic(n) for n in range(2, 13)],
        "all_shape_enumeration": [check_all_shapes(n) for n in range(2, 5)],
        "status": "PASS",
        "limits": "Finite checks support but do not replace the all-n proof. No compilation or novelty audit.",
    }
    target = Path(__file__).with_name("independent_results.json")
    target.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": results["status"], "cyclic_n": [2, 12],
                      "all_shape_enumeration": results["all_shape_enumeration"]}, indent=2))


if __name__ == "__main__":
    main()
