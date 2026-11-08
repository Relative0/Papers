"""Independent bounded exact checks for the typed prediction review."""
from fractions import Fraction as Q
from itertools import product
import json


def hit(q, W):
    return sum(min(q[a] * W[a][l] for a in range(len(q)))
               for l in range(len(W[0])))


def main():
    public = {}
    for k in (2, 3, 4):
        maps = list(product(range(k), repeat=k))
        fixed_counts = {}
        for f in maps:
            n = sum(f[p] == p for p in range(k))
            fixed_counts[n] = fixed_counts.get(n, 0) + 1
        public[k] = {"maps": len(maps), "fixed_point_count_histogram": fixed_counts}

    # Exact grid scans are not continuous LP certificates; values here have
    # elementary analytic certificates supplied in reviewer_report.txt.
    special = []
    for eta in (Q(0), Q(1, 10), Q(1, 3), Q(1, 2)):
        W = ((1-eta, eta), (eta, 1-eta))
        optimum = max(hit((Q(i, 120), 1-Q(i, 120)), W) for i in range(121))
        assert optimum == eta
        special.append({"channel": "BSC", "eta": str(eta), "value": str(optimum)})

    W = ((Q(1), Q(0)), (Q(1, 2), Q(1, 2)))
    optimum = max(hit((Q(i, 120), 1-Q(i, 120)), W) for i in range(121))
    assert optimum == Q(1, 3)
    assert hit((Q(1, 2), Q(1, 2)), W) == Q(1, 4)
    special.append({"channel": "asymmetric", "optimal_prior": ["1/3", "2/3"],
                    "value": str(optimum), "uniform_value": "1/4"})

    # Three signals each exclude a different label: pairwise overlap, no
    # common support, zero point-hit guarantee for every prior.
    W = ((Q(0), Q(1, 2), Q(1, 2)),
         (Q(1, 2), Q(0), Q(1, 2)),
         (Q(1, 2), Q(1, 2), Q(0)))
    for i in range(13):
        for j in range(13-i):
            q = (Q(i, 12), Q(j, 12), Q(12-i-j, 12))
            assert hit(q, W) == 0
    special.append({"channel": "pairwise_not_joint_overlap", "value": "0"})

    threshold = []
    for n in range(1, 41):
        errors = [abs((Q(1) if Q(i, n) < Q(1, 2) else Q(0))-Q(i, n))
                  for i in range(n+1)]
        bound = Q(1, 2) if n % 2 == 0 else Q(n+1, 2*n)
        assert min(errors) == bound
        threshold.append({"N": n, "minimum_law_residual": str(bound)})

    print(json.dumps({"status": "all assertions passed", "public_maps": public,
                      "leakage_checks": special, "threshold_checks": threshold}, indent=2))


if __name__ == "__main__":
    main()
