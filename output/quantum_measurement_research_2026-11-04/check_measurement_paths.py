"""Bounded diagnostics for CM measurement research; no manuscript mutations.

Run from this directory with Python 3 and NumPy/SciPy. The Bell support input
comes from the existing correctness audit, not a newly assumed quantum model.
LP results are numerical diagnostics, not exact quantum-realizability proofs.
"""
import itertools
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import linprog


ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "CM Model Correctness Audit (Technical Report)" / "01_SOURCE_PACKAGE_FROM_PORTFOLIO_20260921" / "audit_package" / "data" / "external_probability_LP.json"
TOL = 1e-8
CM = [np.array(bits, dtype=float).reshape(2, 2) for bits in itertools.product((0, 1), repeat=4)]


def is_effect(matrix):
    return bool(np.allclose(matrix, matrix.T) and np.linalg.eigvalsh(matrix).min() >= -TOL and np.linalg.eigvalsh(np.eye(len(matrix)) - matrix).min() >= -TOL)


def psqrt(matrix):
    values, vectors = np.linalg.eigh(matrix)
    assert values.min() >= -TOL
    return (vectors * np.sqrt(np.maximum(values, 0))) @ vectors.T


raw_effects = [c.astype(int).tolist() for c in CM if is_effect(c)]
completion_error = 0.0
predicate_checks = 0
effects = []
success_choi = []
for c in CM:
    alpha = max(1.0, float(np.linalg.norm(c, 2)))
    k = c / alpha
    success_choi.append(np.outer(k.reshape(4), k.reshape(4)))
    e = k.T @ k
    effects.append(e)
    failure = psqrt(np.eye(2) - e)
    completion_error = max(completion_error, float(np.linalg.norm(e + failure.T @ failure - np.eye(2))))
    assert is_effect(e)
    p = np.diag(c.reshape(4))
    assert is_effect(p) and np.allclose(p @ p, p)
    for d in CM:
        q = np.diag(d.reshape(4))
        assert np.allclose(np.diag((c * d).reshape(4)), p @ q)
        assert np.allclose(np.diag(np.remainder(c + d, 2).reshape(4)), p + q - 2 * p @ q)
        predicate_checks += 1

# AND, interpreted as a one-qubit linear kernel, gives a sharp Z effect.
# The row predicate x, interpreted in the same way, gives a sharp X effect.
and_cm = np.array([[1.0, 0], [0, 0]])
row_cm = np.array([[1.0, 1], [0, 0]])
pz = and_cm.T @ and_cm
px = row_cm.T @ row_cm / 2
commutator = pz @ px - px @ pz
assert np.linalg.norm(commutator) > 0
distinct_effects = []
for effect in effects:
    if not any(np.allclose(effect, other) for other in distinct_effects):
        distinct_effects.append(effect)
assert len(distinct_effects) == 7
assert all(not np.allclose(a, b) for a, b in itertools.combinations(success_choi, 2))
swap = np.array([[0., 1.], [1., 0.]])
kernel_frame_checks = 0
for c in CM:
    alpha = max(1.0, float(np.linalg.norm(c, 2)))
    effect = c.T @ c / alpha**2
    for p, q in itertools.product((np.eye(2), swap), repeat=2):
        transformed = p @ c @ q
        transformed_alpha = max(1.0, float(np.linalg.norm(transformed, 2)))
        assert np.allclose(transformed.T @ transformed / transformed_alpha**2, q.T @ effect @ q)
        kernel_frame_checks += 1

original_support = np.array(json.loads(AUDIT.read_text(encoding="utf-8"))["support"], dtype=int).reshape(3, 3, 2, 2)


def support_analysis(alice, bob):
    support = original_support[np.ix_(alice, bob, range(2), range(2))]
    m, n = len(alice), len(bob)
    count = m * n * 4
    def index(x, y, a, b):
        return ((x * n + y) * 2 + a) * 2 + b

    equations, rhs = [], []
    for x in range(m):
        for y in range(n):
            row = np.zeros(count + 1)
            for a, b in itertools.product(range(2), repeat=2):
                row[index(x, y, a, b)] = 1
            equations.append(row)
            rhs.append(1)
    for x in range(m):
        for y in range(1, n):
            for a in range(2):
                row = np.zeros(count + 1)
                for b in range(2):
                    row[index(x, y, a, b)] += 1
                    row[index(x, 0, a, b)] -= 1
                equations.append(row)
                rhs.append(0)
    for y in range(n):
        for x in range(1, m):
            for b in range(2):
                row = np.zeros(count + 1)
                for a in range(2):
                    row[index(x, y, a, b)] += 1
                    row[index(0, y, a, b)] -= 1
                equations.append(row)
                rhs.append(0)
    inequalities = []
    bounds = []
    for i, allowed in enumerate(support.reshape(-1)):
        bounds.append((0, 1) if allowed else (0, 0))
        if allowed:
            row = np.zeros(count + 1)
            row[i], row[-1] = -1, 1
            inequalities.append(row)
    bounds.append((0, 1))
    objective = np.zeros(count + 1)
    objective[-1] = -1
    result = linprog(objective, A_ub=inequalities, b_ub=np.zeros(len(inequalities)), A_eq=equations, b_eq=rhs, bounds=bounds, method="highs")
    assert result.success, result.message

    covered = np.zeros_like(support)
    assignments = 0
    for av in itertools.product(range(2), repeat=m):
        for bv in itertools.product(range(2), repeat=n):
            if all(support[x, y, av[x], bv[y]] for x in range(m) for y in range(n)):
                assignments += 1
                for x in range(m):
                    for y in range(n):
                        covered[x, y, av[x], bv[y]] = 1
    kind = "strong" if not assignments else "logical_not_strong" if np.any(support > covered) else "local_support"
    labels = "ZXY"
    # Check this LP witness exactly after rational reconstruction. A zero
    # optimum remains a numerical nonexistence diagnostic, not a dual proof.
    rational = [Fraction(float(x)).limit_denominator(100000) for x in result.x]
    for row, value in zip(equations, rhs):
        assert sum(int(a) * b for a, b in zip(row, rational)) == value
    for i, allowed in enumerate(support.reshape(-1)):
        assert rational[i] >= 0
        assert rational[i] >= rational[-1] if allowed else rational[i] == 0
    return {"alice": "".join(labels[x] for x in alice), "bob": "".join(labels[y] for y in bob), "max_min_probability": float(result.x[-1]), "strict_no_signalling_completion": bool(result.x[-1] > TOL), "support_class": kind, "global_assignments": assignments, "rational_probability_witness": [str(x) for x in rational[:-1]]}


subsets = [s for size in range(1, 4) for s in itertools.combinations(range(3), size)]
families = [support_analysis(a, b) for a in subsets for b in subsets]
summary = Counter((len(r["alice"]), len(r["bob"]), r["support_class"], r["strict_no_signalling_completion"]) for r in families)

# The six strictly NS-completable 2-by-2 restrictions are all isomorphic to
# [[1001,1110],[1110,0111]]. This support nevertheless has no faithful quantum
# realization in any dimension. Exact argument, with projectors on a purified
# state psi: put P=A_Z1, Q=B_Z1, R=A_X1, S=B_X1. The two ZZ forbidden events
# give P psi = Q psi = v. ZX11 and XZ11 forbidden give S v = R v = 0.
# Thus T=(I-R)(I-S) is a projection with T v=v. XX00 forbidden gives T psi=0.
# Then 0=<v,T psi>=<T v,psi>=<P psi,psi>=||v||^2, so ZZ11 is also forbidden.
# This contradicts the target support. General POVMs admit a common local
# projective dilation; purification covers mixed states. The argument needs
# no bound on local Hilbert-space dimensions. Relabeling below checks where
# the same argument applies; it is not an SDP quantum-realizability search.
reference = original_support[:2, :2]
def locally_equivalent(table, target):
    for ap in itertools.permutations(range(2)):
        for bp in itertools.permutations(range(2)):
            for af in itertools.product(range(2), repeat=2):
                for bf in itertools.product(range(2), repeat=2):
                    changed = np.array([[[[table[ap[x], bp[y], a ^ af[x], b ^ bf[y]] for b in range(2)] for a in range(2)] for y in range(2)] for x in range(2)])
                    if np.array_equal(changed, target):
                        return True
    return False

equivalent_strict_cases = []
equivalent_non_strict_cases = []
ns_reference = original_support[np.ix_([0, 1], [0, 2], range(2), range(2))]
# Exact NS obstruction for ns_reference=[[1001,0111],[1110,1001]]:
# ZZ and XY impose equal respective marginals. Therefore the sums of the
# outcome-1 marginals agree in ZY and XZ. For any binary joint distribution,
# p11-p00 equals that sum minus one. The forbidden p00|ZY and p11|XZ imply
# p11|ZY=-p00|XZ, so both modal-allowed events must have probability zero.
for case in families:
    if len(case["alice"]) == len(case["bob"]) == 2:
        ai = ["ZXY".index(c) for c in case["alice"]]
        bi = ["ZXY".index(c) for c in case["bob"]]
        table = original_support[np.ix_(ai, bi, range(2), range(2))]
        if case["strict_no_signalling_completion"]:
            assert locally_equivalent(table, reference)
            equivalent_strict_cases.append([case["alice"], case["bob"]])
        else:
            assert locally_equivalent(table, ns_reference)
            equivalent_non_strict_cases.append([case["alice"], case["bob"]])
assert len(equivalent_strict_cases) == 6
assert len(equivalent_non_strict_cases) == 3
out = {
    "scope": "16 raw binary CMs; all 49 nonempty rectangular setting restrictions of the audited three-by-three Bell table",
    "versions": {"numpy": np.__version__, "scipy": scipy.__version__},
    "raw_complex_effect_count": len(raw_effects),
    "raw_complex_effects": raw_effects,
    "normalized_kernel_instruments_verified": len(CM),
    "distinct_normalized_kernel_effects": len(distinct_effects),
    "distinct_success_branch_CP_maps": len(success_choi),
    "kernel_row_column_frame_checks": kernel_frame_checks,
    "max_instrument_completion_error": completion_error,
    "predicate_boolean_pair_checks": predicate_checks,
    "and_and_row_predicate_kernel_effects": {"Z_effect": pz.tolist(), "X_effect": px.tolist(), "commutator": commutator.tolist()},
    "restricted_support_summary": [{"alice_settings": k[0], "bob_settings": k[1], "class": k[2], "strict_no_signalling_completion": k[3], "count": v} for k, v in sorted(summary.items())],
    "restricted_support_cases": families,
    "six_strict_NS_cases_matching_exact_quantum_obstruction": equivalent_strict_cases,
    "three_non_strict_NS_cases_matching_exact_NS_obstruction": equivalent_non_strict_cases,
    "exact_quantum_support_classification": {"faithfully_classically_and_quantum_realizable": 33, "not_faithfully_quantum_realizable": 16, "argument": "Every restriction with at least two settings on each side contains a 2x2 obstruction of one of the two exact types. Restrictions with a single setting on at least one side have all supported events covered by global assignments; their uniform mixture gives a faithful classical and hence separable quantum realization."},
    "limitations": "Quantum obstruction uses the analytic projector argument in this script, not a numerical realization search. No closure claim for a family under transformations; no novelty claim. Strict NS completion is necessary, not sufficient, for quantum realization. Zero LP optima alone do not replace exact dual certificates.",
}
assert len(raw_effects) == 4
assert completion_error < TOL
assert len(families) == 49
assert not families[-1]["strict_no_signalling_completion"]
Path(__file__).with_name("measurement_path_checks.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k != "restricted_support_cases"}, indent=2))
