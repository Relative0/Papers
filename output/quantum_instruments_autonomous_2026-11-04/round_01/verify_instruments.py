"""Bounded corroboration of round-1 proofs. No prior artifacts are written.

Integer matrix assertions are exact. Numerical twirls/witnesses corroborate
the proved diamond norm formula; they do not numerically solve a diamond SDP.
Run: python verify_instruments.py
"""
import hashlib
import itertools as it
import json
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
counts = {}
I = np.eye(2, dtype=np.int64)
P = [np.zeros((2, 2), dtype=np.int64), 2*I,
     np.diag([2, 0]), np.diag([0, 2]),
     np.ones((2, 2), dtype=np.int64), np.array([[1, -1], [-1, 1]])]
# Each array above represents a projector divided by 2.
pair_count = 0
for a, b in it.product(P, repeat=2):
    commute = np.array_equal(a@b, b@a)
    e = a@b@a  # denominator 8
    sharp = np.array_equal(e@e, 8*e)
    order = np.array_equal(e, b@a@b)
    nondisturb = np.array_equal(a@b@a + (2*I-a)@b@(2*I-a), 4*b)
    assert commute == sharp == order == nondisturb
    pair_count += 1
counts['exact_two_projection_pairs'] = pair_count

# All depth-two adaptive binary trees from the six real projectors, with
# all 16 Boolean maps of their four recorded leaves to the final bit.
trees = compressible = sharp_effect_only = 0
for a, b, c in it.product(P, repeat=3):
    ks = [b@a, (2*I-b)@a, c@(2*I-a), (2*I-c)@(2*I-a)]  # denom 4
    assert np.array_equal(sum(ks), 4*I)
    assert np.array_equal(sum(k.T@k for k in ks), 16*I)
    for labels in it.product(range(2), repeat=4):
        trees += 1
        es = [sum((k.T@k for k, label in zip(ks, labels) if label == y), start=np.zeros((2, 2), dtype=np.int64)) for y in range(2)]
        sharp = all(np.array_equal(e@e, 16*e) for e in es)
        if not sharp:
            continue
        same = True
        deterministic = True
        for y, e in enumerate(es):
            group = [k for k, label in zip(ks, labels) if label == y]
            choi = sum((np.outer(k.reshape(-1), k.reshape(-1)) for k in group), start=np.zeros((4, 4), dtype=np.int64))
            same &= np.array_equal(16*choi, np.outer(e.reshape(-1), e.reshape(-1)))
            nonzero = [k for k in group if np.any(k)]
            deterministic &= (len(nonzero) == 1 and np.array_equal(4*nonzero[0], e)) if np.any(e) else len(nonzero) == 0
        assert same == deterministic
        compressible += int(same)
        sharp_effect_only += int(not same)
counts.update(exact_adaptive_tree_output_cases=trees, exact_compressible_cases=compressible, exact_sharp_statistics_but_disturbed_cases=sharp_effect_only)

# Arbitrary Boolean predicates tested exhaustively at n=2: root and both
# children may be any truth table. These are 4096 adaptive trees, 16 output maps.
tables = np.array(list(it.product(range(2), repeat=4)), dtype=np.int64)
common_cases = common_ok = 0
for a, b, c in it.product(tables, repeat=3):
    history = np.where(a == 1, np.where(b == 1, 0, 1), np.where(c == 1, 2, 3))
    fine_mask = history[:, None] == history[None, :]
    for labels in it.product(range(2), repeat=4):
        output = np.array(labels)[history]
        coarse_mask = output[:, None] == output[None, :]
        superoperator_equal = np.array_equal(fine_mask, coarse_mask)
        factor_condition = all(len(set(history[output == y])) <= 1 for y in range(2))
        assert superoperator_equal == factor_condition
        common_cases += 1
        common_ok += int(superoperator_equal)
counts.update(exact_common_context_tree_output_cases=common_cases, exact_common_context_compressible_cases=common_ok)

# Formula-polarity lift and signed variable frames for arbitrary arity,
# exhausted here for all 256 predicates on 3 variables and all 48 signed frames.
bits = np.array(list(it.product(range(2), repeat=3)), dtype=np.int64)
truths = list(it.product(range(2), repeat=8))
frame_checks = 0
for perm in it.permutations(range(3)):
    for flip in it.product(range(2), repeat=3):
        images = bits[:, perm] ^ np.array(flip)
        idx = images @ np.array([4, 2, 1])
        r = np.eye(8, dtype=np.int64)[:, idx]  # R|x> = |g(x)>
        for f in truths:
            d = np.diag(f)
            expected = np.diag(np.array(f)[idx])
            assert np.array_equal(r.T@d@r, expected)
            # Passive relabeling U'=UR, m'=m o g leaves the operator unchanged.
            assert np.array_equal(r@expected@r.T, d)
            frame_checks += 1
counts['exact_three_variable_signed_frame_checks'] = frame_checks

def cp(ks, x):
    return sum((k@x@k.conj().T for k in ks), start=np.zeros_like(x, dtype=complex))

def choi(ks):
    return sum((np.outer(k.reshape(-1), k.reshape(-1).conj()) for k in ks), start=np.zeros((ks[0].size, ks[0].size), dtype=complex))

# Small counterexamples: state-independent vs one state; forgotten-channel
# commutation vs recorded-order invariance; parity measurement disturbance.
pz = np.diag([1., 0.]); px = np.ones((2, 2))/2; eye = np.eye(2)
rho_plus = px.copy()
assert np.allclose(cp([pz, eye-pz], eye/2), eye/2)
assert not np.allclose(cp([pz, eye-pz], rho_plus), rho_plus)
assert not np.allclose(pz@px, px@pz)
z_then_x = [b@a for a in [pz, eye-pz] for b in [px, eye-px]]
x_then_z = [a@b for a in [pz, eye-pz] for b in [px, eye-px]]
assert np.allclose(choi(z_then_x), choi(x_then_z))
assert not np.allclose(choi([px@pz]), choi([pz@px]))

# Global noncommutation on mutually exclusive branches need not obstruct exact
# compression. The reachable leaves are the four coordinate projections.
e = [np.diag([int(j == k) for j in range(4)]) for k in range(4)]
a = e[0]+e[1]
b = e[0]+e[2]
plus01 = np.array([1., 1., 0., 0.])/np.sqrt(2)
c = e[2]+np.outer(plus01, plus01)
leaves = [b@a, (np.eye(4)-b)@a, c@(np.eye(4)-a), (np.eye(4)-c)@(np.eye(4)-a)]
assert not np.allclose(b@c, c@b)
assert all(np.allclose(k, q) for k, q in zip(leaves, e))

# Exact recovery-gate exception: after Z then X, branch-dependent W maps the
# measured X vector back to the original Z label. Two nonzero histories per y.
zvec = [sp.Matrix([1, 0]), sp.Matrix([0, 1])]
xvec = [sp.Matrix([1, 1])/sp.sqrt(2), sp.Matrix([1, -1])/sp.sqrt(2)]
recovery_checks = 0
for az in range(2):
    p = zvec[az]*zvec[az].T
    subtotal = sp.zeros(4)
    for bx in range(2):
        q = xvec[bx]*xvec[bx].T
        w = zvec[az]*xvec[bx].T + zvec[1-az]*xvec[1-bx].T
        assert sp.simplify(w.T*w) == sp.eye(2)
        k = sp.simplify(w*q*p)
        assert k != sp.zeros(2)
        v = sp.Matrix(list(k))
        subtotal += v*v.T
        recovery_checks += 1
    v = sp.Matrix(list(p))
    assert sp.simplify(subtotal - v*v.T) == sp.zeros(4)
counts['exact_recovery_branches'] = recovery_checks

# Sharp diamond norm proof is analytic. Verify its twirl decomposition on all
# matrix units, saturating states, and sample reference-entangled inputs.
rng = np.random.default_rng(20261104)
norm_results = []
max_twirl_error = 0.
max_random_bound_excess = 0.
for sizes in [(1,), (2,), (3,), (4,), (8,), (1, 3), (2, 4)]:
    d = sum(sizes); kmax = max(sizes)
    sectors = []; start = 0
    for size in sizes:
        sectors.append(list(range(start, start+size))); start += size
    r = [np.diag(np.eye(d)[i]) for i in range(d)]
    qs = [sum(r[i] for i in ids) for ids in sectors]
    phase = np.zeros(d, dtype=complex)
    for ids in sectors:
        for j, i in enumerate(ids): phase[i] = np.exp(2j*np.pi*j/kmax)
    u = np.diag(phase)
    for i, j in it.product(range(d), repeat=2):
        x = np.zeros((d, d), dtype=complex); x[i, j] = 1
        for q, ids in zip(qs, sectors):
            f = cp([r[t] for t in ids], x)
            twirl = sum((np.linalg.matrix_power(u, t)@q@x@q@np.linalg.matrix_power(u, t).conj().T for t in range(kmax)), start=np.zeros_like(x))/kmax
            max_twirl_error = max(max_twirl_error, float(np.max(np.abs(f-twirl))))
    target = sectors[sizes.index(kmax)]
    v = np.zeros(d); v[target] = 1/np.sqrt(kmax)
    rho = np.outer(v, v)
    witnessed = sum(np.linalg.svd(q@rho@q-cp([r[i] for i in ids], rho), compute_uv=False).sum() for q, ids in zip(qs, sectors))
    bound = 2*(1-1/kmax)
    assert abs(witnessed-bound) < 1e-10
    for _ in range(20):
        v = rng.normal(size=2*d)+1j*rng.normal(size=2*d); v /= np.linalg.norm(v)
        rho = np.outer(v, v.conj())
        val = 0.
        for q, ids in zip(qs, sectors):
            qa = np.kron(q, np.eye(2))
            diff = qa@rho@qa - cp([np.kron(r[i], np.eye(2)) for i in ids], rho)
            val += np.linalg.svd(diff, compute_uv=False).sum()
        max_random_bound_excess = max(max_random_bound_excess, float(val-bound))
        assert val <= bound+1e-10
    norm_results.append({'history_counts_per_output': sizes, 'predicted_diamond_norm': bound, 'saturating_state_trace_norm': float(witnessed)})
assert max_twirl_error < 1e-10

# Common-context code promise. For parity output, one chosen vector per output
# sector may span a valid code; Bell coherence inside one parity sector fails.
parity = [e[0]+e[3], e[1]+e[2]]
allowed_code = e[0]+e[1]
bell = np.array([1., 0., 0., 1.])/np.sqrt(2)
for q in parity:
    fine = [r4@allowed_code for r4 in e if np.linalg.norm(r4@q) > 0]
    assert np.allclose(choi(fine), choi([q@allowed_code]))
assert not np.allclose(cp(e, np.outer(bell, bell)), cp(parity, np.outer(bell, bell)))

result = {'status':'PASS', 'counts':counts, 'norm_examples':norm_results,
          'max_twirl_matrix_unit_error':max_twirl_error,
          'max_sample_reference_bound_excess':max_random_bound_excess,
          'counterexamples':['Z then constant output vs identity on plus state', 'Z/X forgotten channels commute but recorded branches differ', 'noncommuting off-branch projectors with sharp leaves', 'recovery gates permit two histories for one Lüders output', 'parity statistics equal but Bell coherence destroyed'],
          'versions':{'numpy':np.__version__, 'sympy':sp.__version__},
          'scope':'Exact integer/rational assertions and bounded numerical corroboration. General proofs in THEOREM_PACKAGE.txt; no novelty certification.',
          'verifier_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(HERE/'verification_results.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
print(json.dumps(result, indent=2))
