"""Exact small-instance checks; no optimizer, network, or non-review writes."""
import itertools
import json
from pathlib import Path


def rank(rows):
    basis = {}
    for value in rows:
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    return len(basis)


matrices = circuit_cases = fiber_pairs = 0
for n in range(1, 5):
    for m in range(1, min(n, 3) + 1):
        for rows in itertools.product(range(1 << n), repeat=m):
            if rank(rows) != m:
                continue
            matrices += 1
            cols = [sum(((r >> i) & 1) << j for j, r in enumerate(rows))
                    for i in range(n)]
            active_mask = sum(1 << i for i, col in enumerate(cols) if col)
            N = active_mask.bit_count()
            syndrome = lambda x: sum(((r & x).bit_count() % 2) << j
                                     for j, r in enumerate(rows))
            for x in range(1 << n):
                for initial in range(1 << m):
                    work = initial
                    for i, col in enumerate(cols):
                        if not col:
                            continue
                        pivot = col & -col
                        fanout = col ^ pivot
                        if work & pivot:
                            work ^= fanout
                        if (x >> i) & 1:
                            work ^= pivot
                        if work & pivot:
                            work ^= fanout
                    assert work == initial ^ syndrome(x)
                    circuit_cases += 1
            active_inputs = [x for x in range(1 << n) if not x & ~active_mask]
            fibers = {}
            for x in active_inputs:
                fibers.setdefault(syndrome(x), []).append(x)
            k = 1 << (N - m)
            assert len(fibers) == 1 << m
            assert all(len(fiber) == k for fiber in fibers.values())
            for fiber in fibers.values():
                for u in range(k):
                    for v in range(k):
                        # Character average over the k kernel labels is delta_uv.
                        phase_sum = sum((-1) ** ((a & (u ^ v)).bit_count() % 2)
                                        for a in range(k))
                        assert phase_sum == (k if u == v else 0)
                        fiber_pairs += 1
            assert (N == m) == all(len(fiber) == 1 for fiber in fibers.values())

report = {"status": "PASS", "full_row_rank_matrices": matrices,
          "conjugation_circuit_cases": circuit_cases,
          "phase_average_fiber_pairs": fiber_pairs,
          "scope": "1<=n<=4; 1<=m<=min(n,3); exact integer arithmetic"}
Path(__file__).with_name("independent_checks.json").write_text(
    json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report))
