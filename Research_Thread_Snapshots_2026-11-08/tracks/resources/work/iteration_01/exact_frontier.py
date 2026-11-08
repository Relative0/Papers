"""Bounded exact CPU checks. Python standard library; no network or randomness.

Only writes the explicitly selected output. Conditional masses have denominator
5**t under each hypothesis. All comparisons use integers or Fraction.
"""
import argparse
from fractions import Fraction
from itertools import product
from math import comb, ceil, log2
from pathlib import Path
import json
import time


def serial(x):
    if isinstance(x, Fraction):
        return {"fraction": str(x), "decimal": float(x)}
    if isinstance(x, dict):
        return {str(k): serial(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [serial(v) for v in x]
    return x


def risks(dist, n):
    den = 2 * 5**n
    return (Fraction(sum(min(a, b) for a, b in dist), den),
            sum((Fraction(a*b, den*(a+b)) for a, b in dist), Fraction()))


def grid_risk(dist, n, bits):
    q = 2**bits
    total = 0
    for a, b in dist:
        j = (b*q)//(a+b)
        total += min(a*k*k+b*(q-k)*(q-k) for k in {j, min(q, j+1)})
    return Fraction(total, 2*5**n*q*q)


def partitions(n, cap):
    """Restricted growth strings: all set partitions, at most cap blocks."""
    seq = [0]*n
    def rec(i, highest):
        if i == n:
            yield tuple(seq)
        else:
            for j in range(min(cap-1, highest+1)+1):
                seq[i] = j
                yield from rec(i+1, max(highest, j))
    yield from rec(1, 0)


def advance(dist, mapping):
    # Order is state 0/outcome 0, state 0/outcome 1, state 1/outcome 0, ...
    out = [[0, 0] for _ in range(max(mapping)+1)]
    for i, (a, b) in enumerate(dist):
        for y, (w0, w1) in enumerate(((4, 1), (1, 4))):
            out[mapping[2*i+y]][0] += a*w0
            out[mapping[2*i+y]][1] += b*w1
    return tuple(sorted(tuple(z) for z in out))


def clocked(cap, n):
    layer = {((1, 1),): []}
    counts, attempted = [1], []
    for t in range(1, n+1):
        nxt = {}
        attempts = 0
        for dist, path in layer.items():
            for mapping in partitions(2*len(dist), cap):
                attempts += 1
                new = advance(dist, mapping)
                if new not in nxt:
                    nxt[new] = path + [{"before_sorted_mass_pairs": dist,
                                       "next_partition": mapping,
                                       "after_sorted_mass_pairs": new}]
        layer = nxt
        counts.append(len(layer))
        attempted.append(attempts)
    objectives = {
        "classification": lambda d: risks(d, n)[0],
        "brier_exact_readout": lambda d: risks(d, n)[1],
        **{f"brier_grid_{b}_fractional_bits": lambda d, b=b: grid_risk(d, n, b)
           for b in range(5)},
    }
    results = {}
    for name, score in objectives.items():
        winner = min(layer, key=lambda d: (score(d), d))
        results[name] = {"risk": score(winner), "terminal_mass_pairs": winner,
                         "witness": layer[winner]}
    return {"cap": cap, "n": n, "distinct_mass_vectors_by_time": counts,
            "partitions_attempted_by_time": attempted, "optima": results}


def stationary(cap, horizons=(3, 5)):
    best = {n: {"classification": (Fraction(1), None, None),
                "brier_exact_readout": (Fraction(1), None, None)} for n in horizons}
    evaluated = 0
    for mapping in product(range(cap), repeat=2*cap):
        evaluated += 1
        dist = [(0, 0)]*cap
        dist[0] = (1, 1)
        for t in range(1, max(horizons)+1):
            out = [[0, 0] for _ in range(cap)]
            for i, (a, b) in enumerate(dist):
                for y, (w0, w1) in enumerate(((4, 1), (1, 4))):
                    z = mapping[2*i+y]
                    out[z][0] += a*w0
                    out[z][1] += b*w1
            dist = [tuple(z) for z in out]
            if t in best:
                positive = tuple(z for z in dist if sum(z))
                for name, risk in zip(("classification", "brier_exact_readout"), risks(positive, t)):
                    if risk < best[t][name][0]:
                        best[t][name] = (risk, mapping, dist)
    return {"cap": cap, "transition_tables_evaluated": evaluated,
            "optima_by_horizon": {n: {k: {"risk": v[0], "mapping": v[1],
                                            "terminal_mass_pairs_in_state_order": v[2]}
                                      for k, v in row.items()} for n, row in best.items()}}


def direct(witness, n):
    """Different evaluator: explicit words, never conditional-mass recursion."""
    grouped = {}
    for word in product((0, 1), repeat=n):
        index = 0
        for step, y in zip(witness, word):
            raw = step["next_partition"][2*index+y]
            # Reconstruct raw group masses to determine the canonical new index.
            before = step["before_sorted_mass_pairs"]
            groups = [[0, 0] for _ in range(max(step["next_partition"])+1)]
            for j, (a, b) in enumerate(before):
                for z, (v0, v1) in enumerate(((4, 1), (1, 4))):
                    g = step["next_partition"][2*j+z]
                    groups[g][0] += a*v0
                    groups[g][1] += b*v1
            order = sorted(range(len(groups)), key=lambda j: (groups[j], j))
            index = order.index(raw)
        k = sum(word)
        a, b = 4**(n-k), 4**k
        grouped.setdefault(index, [0, 0])
        grouped[index][0] += a
        grouped[index][1] += b
    return tuple(sorted(tuple(z) for z in grouped.values()))


def threshold_width(n):
    k = n//2 + 1
    widths = []
    for t in range(n+1):
        suffix_functions = {tuple(int(j+s >= k) for s in range(n-t+1))
                            for j in range(t+1)}
        widths.append(len(suffix_functions))
    return widths


def supplemental_checks():
    # An offline encoder sees the complete count before storing its final code.
    count_masses = tuple((comb(3, k)*4**(3-k), comb(3, k)*4**k) for k in range(4))
    offline = {}
    for cap in range(1, 5):
        candidates = []
        for mapping in partitions(4, cap):
            grouped = [[0, 0] for _ in range(max(mapping)+1)]
            for (a, b), j in zip(count_masses, mapping):
                grouped[j][0] += a
                grouped[j][1] += b
            candidates.append(tuple(tuple(z) for z in grouped))
        offline[cap] = {"classification": min(risks(d, 3)[0] for d in candidates),
                        "brier": min(risks(d, 3)[1] for d in candidates)}
    margins = {}
    for n in (1, 3, 5, 7, 9, 11):
        k = n//2
        gap = min(Fraction(abs(4**(n-sum(w))-4**sum(w)), 2*5**n)
                  for w in product((0, 1), repeat=n))
        assert gap == Fraction(3*4**k, 2*5**n)
        margins[n] = gap
    # Full-support correlated prior, independent component noises.
    prior = {(0, 0): Fraction(3, 8), (0, 1): Fraction(1, 8),
             (1, 0): Fraction(1, 8), (1, 1): Fraction(3, 8)}
    y = (0, 1)
    weights = {h: p*product_likelihood(h, y) for h, p in prior.items()}
    joint_marginal = sum(w for h, w in weights.items() if h[0]) / sum(weights.values())
    assert joint_marginal == Fraction(13, 41)
    # Verify exact factorization under a genuinely product prior and kernel.
    for y in product((0, 1), repeat=2):
        weights = {h: Fraction(1, 4)*product_likelihood(h, y) for h in prior}
        total = sum(weights.values())
        for h in prior:
            expected = Fraction(4 if h[0] == y[0] else 1, 5)*Fraction(4 if h[1] == y[1] else 1, 5)
            assert weights[h]/total == expected
    return {"offline_count_quantization": offline, "minimum_positive_majority_risk_gap": margins,
            "correlated_prior_counterexample": {"observed_y": (0, 1),
                 "correct_posterior_theta1_1": joint_marginal,
                 "local_only_posterior_theta1_1": Fraction(1, 5)},
            "independent_two_component_factorization_cases": 16}


def product_likelihood(h, y):
    return Fraction(4 if h[0] == y[0] else 1, 5)*Fraction(4 if h[1] == y[1] else 1, 5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    start = time.perf_counter()
    c = [clocked(m, 3) for m in range(1, 5)]
    s = [stationary(m) for m in range(1, 5)]
    checked = 0
    for result in c:
        for opt in result["optima"].values():
            assert direct(opt["witness"], 3) == opt["terminal_mass_pairs"]
            checked += 1
    width_results = {n: threshold_width(n) for n in (1, 3, 5, 7, 9, 11)}
    assert all(max(w) == n//2+2 for n, w in width_results.items())
    assert c[0]["optima"]["classification"]["risk"] == Fraction(1, 2)
    assert c[1]["optima"]["classification"]["risk"] == Fraction(19, 125)
    assert c[2]["optima"]["classification"]["risk"] == Fraction(13, 125)
    assert c[3]["optima"]["brier_exact_readout"]["risk"] == Fraction(4**3, 5**3*65)+Fraction(3*16, 5**4)
    results = {"model": {"prior_theta_1": "1/2", "noise": "1/5", "fixed_n": 3,
                         "readout": "terminal state only; no bypass to last observation",
                         "brier": "scalar squared error, not doubled two-class score"},
               "clocked": c, "stationary": s,
               "width_checks": width_results,
               "supplemental": supplemental_checks(),
               "validation": {"independent_word_evaluations_of_winners": checked,
                              "assertions": "passed"},
               "elapsed_seconds": time.perf_counter()-start}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(serial(results), indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"elapsed_seconds": results["elapsed_seconds"],
                      "clocked": [{"M": x["cap"], "layers": x["distinct_mass_vectors_by_time"],
                                   "risks": {k: serial(v["risk"]) for k, v in x["optima"].items()}}
                                  for x in c],
                      "stationary": [{"M": x["cap"], "tables": x["transition_tables_evaluated"],
                                      "risks": {n: {k: serial(v["risk"]) for k, v in row.items()}
                                                for n, row in x["optima_by_horizon"].items()}} for x in s]}, indent=2))


if __name__ == "__main__":
    main()
