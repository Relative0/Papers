"""Independent full-cube leaf audit. Standard library; no optimizer imports.

Run from any directory: python -B <path>/leaf_audit.py
Writes only leaf_audit_results.json alongside this file.
"""
from collections import Counter
from itertools import product
import hashlib
import json
from pathlib import Path
import random


def truth_table(b):
    n = b + (1 << b)
    rows = list(product((0, 1), repeat=n))
    targets = []
    for row in rows:
        address = sum(row[j] << j for j in range(b))
        targets.append(row[b + address])
    return rows, targets


def enumerate_leaves(b):
    rows, targets = truth_table(b)
    n = len(rows[0])
    all_rows = (1 << len(rows)) - 1
    truth_ones = sum(1 << i for i, v in enumerate(targets) if v)
    masks = [[sum(1 << i for i, row in enumerate(rows) if row[j] == v)
              for v in (0, 1)] for j in range(n)]
    counts = Counter()
    min_fixed = n
    by_r = {}
    for partial in product((-1, 0, 1), repeat=n):
        # Oracle: filter the complete truth table, independent of leaf formula.
        compatible = all_rows
        for j, v in enumerate(partial):
            if v != -1:
                compatible &= masks[j][v]
        assert compatible
        ones = compatible & truth_ones
        oracle_constant = ones == 0 or ones == compatible

        # Candidate characterization uses only the coordinate constraints.
        addresses = [a for a in range(1 << b)
                     if all(partial[j] == -1 or partial[j] == ((a >> j) & 1)
                            for j in range(b))]
        selected = [partial[b + a] for a in addresses]
        formula_constant = -1 not in selected and len(set(selected)) == 1
        assert oracle_constant == formula_constant, (b, partial)
        r = partial[:b].count(-1)
        assert len(addresses) == 1 << r
        fixed = n - partial.count(-1)
        counts['all_partial_assignments'] += 1
        if oracle_constant:
            assert selected[0] == int(ones != 0)
            assert fixed >= b - r + (1 << r) >= b + 1
            counts['constant_partial_assignments'] += 1
            min_fixed = min(min_fixed, fixed)
            item = by_r.setdefault(str(r), {'count': 0, 'min_fixed': n,
                                            'lower_bound': b - r + (1 << r)})
            item['count'] += 1
            item['min_fixed'] = min(item['min_fixed'], fixed)
    assert counts['all_partial_assignments'] == 3 ** n
    assert min_fixed == b + 1

    # Direct execution of address-first on EVERY input, with bit acquisition count.
    path_lengths = Counter()
    for row, answer in zip(rows, targets):
        acquired = {j: row[j] for j in range(b)}
        index = sum(acquired[j] << j for j in range(b))
        acquired[b + index] = row[b + index]
        assert acquired[b + index] == answer
        path_lengths[len(acquired)] += 1
    assert dict(path_lengths) == {b + 1: len(rows)}
    return {'b': b, 'coordinate_count': n, 'truth_table_rows': len(rows),
            **counts, 'minimum_fixed_at_correct_leaf': min_fixed,
            'by_unread_address_count': by_r,
            'address_first_path_length_histogram': dict(path_lengths)}


def adaptive_transcript_checks():
    rng = random.Random(610211)
    totals = Counter()
    for b in range(4):
        rows, targets = truth_table(b)
        n = len(rows[0])
        for repetition in range(12):
            # A random adaptive tree that eventually reads every coordinate.
            # Some nodes explicitly repeat their current test once on each edge.
            def build(remaining, prefix):
                if not remaining:
                    address = sum(prefix[j] << j for j in range(b))
                    return ('leaf', prefix[b + address])
                query = rng.choice(remaining)
                rest = tuple(j for j in remaining if j != query)
                children = []
                for value in (0, 1):
                    child = build(rest, {**prefix, query: value})
                    if rng.randrange(3) == 0:
                        child = ('query', query, child, child)
                    children.append(child)
                return ('query', query, *children)

            tree = build(tuple(range(n)), {})
            # Record each actual prefix and the set of complete inputs reaching it.
            reached = {}
            constraints = {}
            outputs = {}
            for idx, row in enumerate(rows):
                node, history, assignments = tree, (), {}
                while True:
                    reached.setdefault(history, set()).add(idx)
                    constraints[history] = tuple(sorted(assignments.items()))
                    if node[0] == 'leaf':
                        outputs[history] = node[1]
                        assert node[1] == targets[idx]
                        break
                    query = node[1]
                    value = row[query]
                    if query in assignments:
                        totals['repeated_query_executions'] += 1
                    assignments[query] = value
                    history += ((query, value),)
                    node = node[2 + value]
            for history, reached_rows in reached.items():
                consistent = {i for i, row in enumerate(rows)
                              if all(row[j] == v for j, v in constraints[history])}
                assert reached_rows == consistent
                totals['verified_transcript_prefixes'] += 1
                if history in outputs:
                    assert len(constraints[history]) >= b + 1
                    totals['verified_leaves'] += 1
            totals['adaptive_trees'] += 1
    return dict(totals)


def boundary_witnesses():
    rows, values = truth_table(1)
    promise = [(row, value) for row, value in zip(rows, values) if row[1] == row[2]]
    assert len(promise) == 4
    assert {row[0] for row, _ in promise} == {0, 1}
    assert {value for _, value in promise} == {0, 1}
    assert all(row[1] == value for row, value in promise)
    # If correctness is required only on the positive support of a point prior,
    # a zero-query constant policy is valid there and fails elsewhere on the cube.
    point = rows[0]
    point_value = values[0]
    failures = sum(value != point_value for value in values)
    assert failures == 4
    return {'promise': {'b': 1, 'constraint': 'd0=d1',
                        'feasible_rows': [list(row) for row, _ in promise],
                        'query': 'd0', 'exact_cost': 1, 'b_plus_one': 2,
                        'target_nonconstant': True, 'both_addresses_feasible': True},
            'prior_support_only': {'b': 1, 'prior_point': list(point),
                                   'constant_output': point_value, 'query_cost': 0,
                                   'full_cube_incorrect_rows': failures,
                                   'valid_under_full_cube_exactness': False}}


def main():
    results = {'status': 'PASS', 'method': 'full truth-table bitset oracle versus partial-assignment leaf characterization',
               'exhaustive_leaf_checks': [enumerate_leaves(b) for b in range(4)],
               'adaptive_transcript_checks': adaptive_transcript_checks(),
               'boundary_witnesses': boundary_witnesses(),
               'limits': ['Finite checks support but do not prove the all-b theorem.',
                          'Adaptive tree samples test transcript semantics, not all policies.',
                          'No optimizer, recurrence, compiler, network, or novelty search used.']}
    results['script_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    out = Path(__file__).with_name('leaf_audit_results.json')
    out.write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
