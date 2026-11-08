"""Exact round-06 certificate. No numerical solver, network, or old builder.

Enumerates partitions recursively (not the reviewer's function-blind shapes),
including refinements at constant nodes. Uses installed SymPy rational algebra.
"""
from functools import lru_cache
from pathlib import Path
import hashlib
import json
import sympy as s

P = Path(__file__).parent
checks = 0


def check(condition):
    global checks
    assert bool(condition)
    checks += 1


f = tuple(int(x in (0, 7)) for x in range(8))


@lru_cache(None)
def partitions(xs, remaining):
    out = set()
    if len({f[x] for x in xs}) == 1:
        out.add((xs,))
    for bit in remaining:
        rest = tuple(i for i in remaining if i != bit)
        left = tuple(x for x in xs if not (x >> bit & 1))
        right = tuple(x for x in xs if x >> bit & 1)
        for a in partitions(left, rest):
            for b in partitions(right, rest):
                out.add(tuple(sorted(a + b)))
    return frozenset(out)


def make_tree(last):
    first, second = [i for i in range(3) if i != last]

    def node2(a):
        children = []
        for b in range(2):
            if a != b:
                children.append({'out': 0})
            else:
                children.append({'query': last,
                                 'zero': {'out': int(a == 0)},
                                 'one': {'out': int(a == 1)}})
        return {'query': second, 'zero': children[0], 'one': children[1]}

    return {'query': first, 'zero': node2(0), 'one': node2(1)}


def evaluate(tree, x):
    path = []
    while 'query' in tree:
        bit = tree['query']
        value = x >> bit & 1
        path.append((bit, value))
        tree = tree['one' if value else 'zero']
    return tree['out'], tuple(path)


def tree_partition(tree):
    groups = {}
    for x in range(8):
        y, path = evaluate(tree, x)
        check(y == f[x])
        check(len(path) <= 3)
        groups.setdefault((y, path), []).append(x)
    return tuple(sorted(tuple(xs) for xs in groups.values())), [
        {'output': y, 'path': path, 'inputs': xs}
        for (y, path), xs in groups.items()]


def kernel(part, xs):
    return s.Matrix([[int(any(i in h and j in h for h in part))
                      for j in xs] for i in xs])


all_parts = partitions(tuple(range(8)), (0, 1, 2))
profiles = []
uniform_energies = []
for part in all_parts:
    zero = [h for h in part if f[h[0]] == 0]
    one = [h for h in part if f[h[0]] == 1]
    check(all(len(h) <= 2 for h in zero))
    check(sum(len(h) == 2 for h in zero) <= 2)
    check(len(zero) >= 4)
    check(len(one) == 2)
    score = sum(s.Rational(len(h)**2, 36) for h in zero)
    check(score <= s.Rational(5, 18))
    uniform_energies.append(score)
    profiles.append([len(zero), len(one)])
K = min(map(max, profiles))
check(K == 4)
check(max(uniform_energies) == s.Rational(5, 18))

trees = [make_tree(k) for k in range(3)]
witness_parts = []
paths = []
for t in trees:
    part, table = tree_partition(t)
    check(part in all_parts)
    check(sum(f[h[0]] == 0 for h in part) == 4)
    check(sum(f[h[0]] == 1 for h in part) == 2)
    witness_parts.append(part)
    paths.append(table)

certs = {}
for y in (0, 1):
    xs = [x for x in range(8) if f[x] == y]
    C = sum((kernel(part, xs) for part in witness_parts),
            s.zeros(len(xs))) / 3
    q = s.ones(len(xs), 1) / len(xs)
    lam = (q.T * C * q)[0]
    check(C * q == lam * s.ones(len(xs), 1))
    check(all(e > 0 for e in C.eigenvals()))
    check(all(C[i, i] == 1 for i in range(len(xs))))
    # Explicit exact feasibility certificate for the finite SDP.
    a = C * q
    block = C.row_join(a).col_join(a.T.row_join(s.Matrix([[lam]])))
    factor = s.eye(len(xs)).col_join(q.T)
    check(block == factor * C * factor.T)
    check(all(v >= lam for v in a))
    check(lam >= s.Rational(5, 18))
    if y == 0:
        adjacency = s.Matrix([[int((i ^ j).bit_count() == 1)
                               for j in xs] for i in xs])
        check(C == s.eye(6) + adjacency / 3)
        check(adjacency * s.ones(6, 1) == 2 * s.ones(6, 1))
        edges = [(i, j) for i in range(6) for j in range(i + 1, 6)
                 if adjacency[i, j]]
        incidence = s.zeros(6, len(edges))
        for k, (i, j) in enumerate(edges):
            incidence[i, k] = incidence[j, k] = 1
        check(C == (s.eye(6) + incidence * incidence.T) / 3)
        check(lam == s.Rational(5, 18))
    else:
        check(C == s.eye(2))
        check(lam == s.Rational(1, 2))
    certs[y] = {'inputs': xs, 'collision': [[str(v) for v in row]
                                         for row in C.tolist()],
                'minimizer': [str(v) for v in q], 'value': str(lam),
                'sdp_a': [str(v) for v in a], 'sdp_b': str(lam)}

det = 2 * (1 - s.Rational(1, K))
randomized = 2 * (1 - s.Rational(5, 18))
check(det == s.Rational(3, 2))
check(randomized == s.Rational(13, 9))
check(det - randomized == s.Rational(1, 18))
# Connect clean example to the stored first discovery by the exact cube map.
discovery = json.loads((P / 'search_results.json').read_text())
original = discovery['candidate']['truth_lsb_first']
check(all(original[x] == f[x ^ 3] for x in range(8)))

result = {'status': 'PASS', 'assertions': checks, 'arithmetic': 'exact SymPy rationals',
          'n': 3, 'depth_budget': 3, 'truth_lsb_first': f,
          'all_correct_partitions_including_refinements': len(all_parts),
          'profiles': sorted({tuple(p) for p in profiles}),
          'max_uniform_zero_energy_all_partitions': '5/18',
          'minimum_deterministic_K': K, 'deterministic_optimum': str(det),
          'randomized_optimum': str(randomized), 'strict_gap': str(det-randomized),
          'trees': trees, 'weights': ['1/3'] * 3, 'paths': paths,
          'fiber_certificates': certs,
          'discovery_equivalence': 'f_discovery(x)=f_clean(x XOR 3)',
          'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'limitations': 'General recovery and SDP exactness are proved in text; finite checks are not formal verification.'}
(P / 'exact_results.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k: result[k] for k in ('status', 'assertions',
      'all_correct_partitions_including_refinements', 'deterministic_optimum',
      'randomized_optimum', 'strict_gap')}, indent=2))
