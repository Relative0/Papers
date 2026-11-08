"""Bounded, exact-rational CPU checks for continuous predictive robustness.

Python >=3.10, standard library only. No network, randomness, or external writes.
Run: python checks.py --output checks.json
The output path must not already exist, preserving earlier results.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import time
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

ETA, D, A, W = F(1, 20), F(1, 10), F(1, 2), F(1, 20)
G = tuple(F(-2) + j * ETA for j in range(81))
ALL = (1 << 80) - 1
NEG = (1 << 40) - 1
POS = ALL ^ NEG
U = (-1, 0, 1)
CUTS = tuple(sorted(range(1, 80), key=lambda j: (abs(G[j]), G[j])))
LOW = tuple((1 << j) - 1 for j in range(81))


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def cell_of(x):
    assert G[0] <= x <= G[80]
    return min(79, (x - G[0]) // ETA)


def contains(mask, x):
    return bool(mask & (1 << cell_of(x)))


def cover(lo, hi, right_closed):
    """Grid cover of [lo,hi] or [lo,hi), exact at all boundaries."""
    assert G[0] <= lo < hi <= G[80]
    start = (lo - G[0]) // ETA
    v = (hi - G[0]) / ETA
    end = v.numerator // v.denominator if right_closed else -((-v.numerator) // v.denominator) - 1
    start, end = max(0, start), min(79, end)
    return LOW[end + 1] ^ LOW[start]


def intersects(lo, hi, right_closed, j):
    # Both lower endpoints are closed. The cell's right endpoint is closed only at 2.
    left, right = max(lo, G[j]), min(hi, G[j + 1])
    if left < right:
        return True
    if left > right:
        return False
    in_image = lo <= left and (left < hi or (right_closed and left == hi))
    in_cell = G[j] <= left and (left < G[j + 1] or (j == 79 and left == G[j + 1]))
    return in_image and in_cell


TRANS = {}
for u in U:
    for j in range(80):
        lo, hi = A * G[j] + A * u - W, A * G[j + 1] + A * u + W
        TRANS[u, j] = cover(lo, hi, j == 79)


@lru_cache(None)
def post(mask, u):
    result = 0
    for j in members(mask):
        result |= TRANS[u, j]
    return result


def output_set(mask):
    return tuple(b for b, region in ((0, NEG), (1, POS)) if mask & region)


def trit_cell(j, u):
    labels = output_set(TRANS[u, j])
    return labels[0] if len(labels) == 1 else "?"


TRIT_MASK = {(u, t): sum(1 << j for j in range(80) if trit_cell(j, u) == t)
             for u in U for t in (0, "?", 1)}


def trits(mask, u):
    return tuple(t for t in (0, "?", 1) if mask & TRIT_MASK[u, t])


@lru_cache(None)
def depth(mask, u):
    labels = trits(mask, u)
    if len(labels) == 1:
        return 0
    lower_bound = 1 if len(labels) == 2 else 2
    best = 80
    for cut in CUTS:
        b0, b1 = mask & LOW[cut], mask & (ALL ^ LOW[cut])
        if b0 and b1:
            value = 1 + max(depth(b0, u), depth(b1, u))
            best = min(best, value)
            if best == lower_bound:
                break
    return best


def acquire(mask, u, x):
    queries = []
    while len(trits(mask, u)) > 1:
        target_depth = depth(mask, u)
        for cut in CUTS:
            b0, b1 = mask & LOW[cut], mask & (ALL ^ LOW[cut])
            if b0 and b1 and 1 + max(depth(b0, u), depth(b1, u)) == target_depth:
                answer = int(x >= G[cut])
                queries.append({"threshold": str(G[cut]), "answer": answer})
                mask = b1 if answer else b0
                assert contains(mask, x)
                break
        else:
            raise AssertionError("No optimal query")
    return mask, queries


def intervals(mask):
    result, j = [], 0
    while j < 80:
        if not mask & (1 << j):
            j += 1
            continue
        first = j
        while j + 1 < 80 and mask & (1 << (j + 1)):
            j += 1
        result.append({"lo": str(G[first]), "hi": str(G[j + 1]), "right_closed": j == 79})
        j += 1
    return result


def main():
    started = time.perf_counter()
    # Independently construct every transition via 80 explicit interval intersections.
    edges = 0
    max_cover_excess = F(0)
    for (u, j), mask in TRANS.items():
        lo, hi = A * G[j] + A * u - W, A * G[j + 1] + A * u + W
        independent = sum(1 << k for k in range(80) if intersects(lo, hi, j == 79, k))
        assert independent == mask
        indices = tuple(members(mask))
        assert indices and indices == tuple(range(indices[0], indices[-1] + 1))
        excess = max(lo - G[indices[0]], G[indices[-1] + 1] - hi)
        assert 0 <= excess <= ETA
        max_cover_excess = max(max_cover_excess, excess)
        edges += len(indices)
        for k in indices:
            assert intersects(lo, hi, j == 79, k)

    # Independent analytic cut check, including strict/weak endpoint conventions.
    for u in U:
        for j in range(80):
            right_closed = j == 79
            analytic = (1 if G[j] >= D - u else
                        0 if G[j + 1] < -D - u or (G[j + 1] == -D - u and not right_closed) else "?")
            assert analytic == trit_cell(j, u)

    # Exhaustive bottom-up decision-tree optimization on every connected cell belief.
    depth_hist = {"0": 0, "1": 0, "2": 0}
    candidates = 0
    for u in U:
        table = {}
        for length in range(1, 81):
            for i in range(81 - length):
                j = i + length - 1
                mask = LOW[j + 1] ^ LOW[i]
                n = len(trits(mask, u))
                if n == 1:
                    val = 0
                else:
                    costs = []
                    for cut in range(i + 1, j + 1):
                        candidates += 1
                        costs.append(1 + max(table[i, cut - 1], table[cut, j]))
                    val = min(costs)
                table[i, j] = val
                assert val == (0 if n == 1 else 1 if n == 2 else 2)
                depth_hist[str(val)] += 1

    # Exhaustive concrete paths for seven starts, every control, and both extreme
    # disturbances. The mathematical containment proof also covers non-extreme d.
    concrete_nodes = 0
    concrete_leaves = 0
    starts = tuple(map(F, (-2, F(-8, 5), F(-1, 10), 0, F(1, 10), F(8, 5), 2)))

    def walk(x, mask, remaining):
        nonlocal concrete_nodes, concrete_leaves
        concrete_nodes += 1
        assert contains(mask, x)
        assert int(x >= 0) in output_set(mask)
        if remaining == 0:
            concrete_leaves += 1
            return
        for u in U:
            nxt = post(mask, u)
            for w in (-W, W):
                walk(A * x + A * u + w, nxt, remaining - 1)

    for x in starts:
        walk(x, 1 << cell_of(x), 5)

    # Check the symbolic tube on all 80 initial cells and all action words to depth5.
    envelope_nodes = 0

    def envelope(mask, z, radius, remaining):
        nonlocal envelope_nodes
        envelope_nodes += 1
        idx = tuple(members(mask))
        assert G[idx[0]] >= z - radius
        assert G[idx[-1] + 1] <= z + radius
        if remaining:
            for u in U:
                envelope(post(mask, u), A * z + A * u, A * radius + W + ETA, remaining - 1)

    for j in range(80):
        envelope(1 << j, (G[j] + G[j + 1]) / 2, ETA / 2, 5)

    initial = cover(F(-9, 5), F(-6, 5), False) | cover(F(6, 5), F(9, 5), False)
    x, mask = F(8, 5), initial
    selective = []
    for k in range(6):
        before = mask
        mask, queries = acquire(mask, 0, x)
        forecast = output_set(post(mask, 0))
        if k < 5:
            assert forecast == (1,)
        else:
            # The controller must still distinguish the dead zone from the
            # robust-positive part of its current belief. It pays one query
            # to diagnose that exact future-bit certification is impossible.
            assert forecast == (0, 1)
            assert queries == [{"threshold": "1/10", "answer": 0}]
        selective.append({"k": k, "time": f"{k}*log(2)", "x": str(x),
                          "before": intervals(before), "queries": queries,
                          "after": intervals(mask), "next_labels": forecast})
        mask, x = post(mask, 0), A * x
    assert sum(len(row["queries"]) for row in selective[:5]) == 3

    periodic_mask, periodic_x = initial, F(8, 5)
    periodic_queries = []
    for k in range(5):
        cut = 40 if k == 0 else 42  # 0 first, then 1/10 at every sample.
        answer = int(periodic_x >= G[cut])
        periodic_mask &= (ALL ^ LOW[cut]) if answer else LOW[cut]
        assert contains(periodic_mask, periodic_x)
        assert output_set(post(periodic_mask, 0)) == (1,)
        periodic_queries.append({"k": k, "threshold": str(G[cut]), "answer": answer})
        periodic_mask, periodic_x = post(periodic_mask, 0), A * periodic_x

    # Two all-positive sign-only observation histories with different fourth bits.
    low = [F(6, 5)]
    high = [F(8, 5)]
    for _ in range(4):
        low.append(A * low[-1] - W)
        high.append(A * high[-1])
    assert all(y > 0 for y in low[:4] + high[:4])
    assert low[4] < 0 < high[4]

    # Nontransitivity and the exact-state disturbance obstruction.
    assert F(2, 5) <= F(1, 2) and F(4, 5) > F(1, 2)
    assert A * F(1, 2) - A < 0 <= A * F(3, 2) - A
    dead_successors = (A * F(1, 20) - W, A * F(1, 20) + W)
    assert dead_successors == (F(-1, 40), F(3, 40))
    assert int(dead_successors[0] >= 0) != int(dead_successors[1] >= 0)

    return {
        "status": "PASS",
        "python": platform.python_version(),
        "arithmetic": "fractions.Fraction; no floating-point proof decisions",
        "parameters": {"D": str(D), "eta": str(ETA), "a": str(A), "w_max": str(W),
                       "sampling_interval": "log(2)", "cells": 80, "actions": list(U)},
        "transition_checks": {"cell_action_pairs": len(TRANS), "edges": edges,
                              "independent_intersection_tests": len(TRANS) * 80,
                              "max_one_step_outward_excess": str(max_cover_excess)},
        "decision_trees": {"connected_beliefs_all_actions": 3 * 80 * 81 // 2,
                           "candidate_splits_evaluated": candidates,
                           "optimal_depth_histogram": depth_hist,
                           "formula": "depth=ceil(log2(number of represented robust trits))"},
        "concrete_extreme_paths": {"starts": list(map(str, starts)), "horizon": 5,
                                   "nodes": concrete_nodes, "leaves": concrete_leaves},
        "nominal_envelope": {"all_initial_cells": 80, "horizon": 5,
                             "nodes_all_control_words": envelope_nodes},
        "selective_path": selective,
        "periodic_comparator_queries": periodic_queries,
        "selective_cost": {"probes_for_first_five_forecasts": 3,
                           "periodic_fresh_trit_acquisition_probes": 5,
                           "saving_in_units_of_probe_cost_c": 2,
                           "qualification": "one specified path, not an expected or worst-case saving"},
        "sign_only_history_counterexample": {"low_states": list(map(str, low)),
                                              "high_states": list(map(str, high))},
        "exact_state_failure": {"x": "1/20", "u": 0, "successors": list(map(str, dead_successors))},
        "runtime_seconds": round(time.perf_counter() - started, 6),
        "checks_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "Finite enumeration corroborates the written proof; it is not a proof over all real trajectories."
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit(f"Refusing to overwrite {args.output}")
    result = main()
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps({k: result[k] for k in ("status", "transition_checks", "decision_trees", "concrete_extreme_paths", "nominal_envelope", "selective_cost", "runtime_seconds")}, indent=2))
