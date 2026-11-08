"""Bounded exact ROBDD feasibility study; Python standard library only.

Research prototype, not a Tensor Logic runtime or a proof-assistant certificate.
No truth-table expansion is used for the 24-bit symbolic example.
Small truth tables below are independent test oracles.
"""
from functools import lru_cache
from itertools import product
from pathlib import Path
import json
import random


class BDD:
    def __init__(self):
        self.nodes = [None, None]
        self.unique = {}

    def mk(self, var, lo, hi):
        if lo == hi:
            return lo
        key = (var, lo, hi)
        if key not in self.unique:
            self.unique[key] = len(self.nodes)
            self.nodes.append(key)
        return self.unique[key]

    def var(self, v):
        return self.mk(v, 0, 1)

    @lru_cache(None)
    def op(self, table, a, b):
        # Table bit 2*a+b is the Boolean output for arguments (a,b).
        if a < 2 and b < 2:
            return (table >> (2 * a + b)) & 1
        va = self.nodes[a][0] if a >= 2 else float('inf')
        vb = self.nodes[b][0] if b >= 2 else float('inf')
        v = min(va, vb)
        al, ah = self.nodes[a][1:] if va == v else (a, a)
        bl, bh = self.nodes[b][1:] if vb == v else (b, b)
        return self.mk(v, self.op(table, al, bl), self.op(table, ah, bh))

    def neg(self, a):
        return self.op(6, a, 1)

    def both(self, a, b):
        return self.op(8, a, b)

    def either(self, a, b):
        return self.op(14, a, b)

    def fold(self, roots, table=8, initial=1):
        for root in roots:
            initial = self.op(table, initial, root)
        return initial

    def compose(self, root, replacements):
        # General simultaneous substitution through ITE, also valid for reordering.
        @lru_cache(None)
        def rec(u):
            if u < 2:
                return u
            v, lo, hi = self.nodes[u]
            sel = replacements.get(v, self.var(v))
            return self.either(self.both(self.neg(sel), rec(lo)),
                               self.both(sel, rec(hi)))
        return rec(root)

    def exists(self, root, variables):
        @lru_cache(None)
        def rec(u):
            if u < 2:
                return u
            v, lo, hi = self.nodes[u]
            lo, hi = rec(lo), rec(hi)
            return self.either(lo, hi) if v in variables else self.mk(v, lo, hi)
        return rec(root)

    def flip(self, root, variables):
        @lru_cache(None)
        def rec(u):
            if u < 2:
                return u
            v, lo, hi = self.nodes[u]
            lo, hi = rec(lo), rec(hi)
            return self.mk(v, hi, lo) if v in variables else self.mk(v, lo, hi)
        return rec(root)

    def evaluate(self, root, assignment):
        while root >= 2:
            v, lo, hi = self.nodes[root]
            root = hi if assignment.get(v, 0) else lo
        return root

    def witness(self, root):
        if root == 0:
            return None
        assignment = {}
        while root >= 2:
            v, lo, hi = self.nodes[root]
            assignment[v] = int(lo == 0)
            root = hi if lo == 0 else lo
        return assignment

    def reachable(self, roots):
        seen = set()
        stack = list(roots)
        while stack:
            u = stack.pop()
            if u < 2 or u in seen:
                continue
            seen.add(u)
            stack.extend(self.nodes[u][1:])
        return seen

    def support(self, root):
        return {self.nodes[u][0] for u in self.reachable([root])}

    def validate(self):
        for u, item in enumerate(self.nodes[2:], 2):
            v, lo, hi = item
            assert lo != hi and self.unique[item] == u
            for child in (lo, hi):
                assert child < u
                assert child < 2 or self.nodes[child][0] > v


def certificate(m, observations, f, n):
    """No conflicting same-observation pair iff f factors through observations."""
    prime = {2*i: m.var(2*i+1) for i in range(n)}
    same = m.fold(m.op(9, p, m.compose(p, prime)) for p in observations)
    bad = m.both(same, m.op(6, f, m.compose(f, prime)))
    w = m.witness(bad)
    if w is not None:
        x = {2*i: w.get(2*i, 0) for i in range(n)}
        y = {2*i: w.get(2*i+1, 0) for i in range(n)}
        assert all(m.evaluate(p, x) == m.evaluate(p, y) for p in observations)
        assert m.evaluate(f, x) != m.evaluate(f, y)
    return bad, w, same


def synthesize(m, observations, f, n):
    """Standard existential image construction; behavior off the image is zero."""
    zs = [2*n+i for i in range(len(observations))]
    relation = m.fold(m.op(9, m.var(z), p) for z, p in zip(zs, observations))
    h = m.exists(m.both(relation, f), set(range(0, 2*n, 2)))
    assert m.compose(h, dict(zip(zs, observations))) == f
    return h, zs


def from_table(m, variables, mask):
    def rec(j, index):
        if j == len(variables):
            return (mask >> index) & 1
        return m.mk(variables[j], rec(j+1, index), rec(j+1, index | (1 << j)))
    return rec(0, 0)


def exhaustive_checks():
    m = BDD()
    fs = [from_table(m, [0, 2], i) for i in range(16)]
    states = [{0: i & 1, 2: (i >> 1) & 1} for i in range(4)]
    cases = accepted = 0
    for p, q, f in product(fs, repeat=3):
        bad, _, _ = certificate(m, [p, q], f, 2)
        values = {}
        expected = True
        for state in states:
            key = tuple(m.evaluate(g, state) for g in (p, q))
            value = m.evaluate(f, state)
            if key in values and values[key] != value:
                expected = False
            values[key] = value
        assert (bad == 0) == expected
        if expected:
            synthesize(m, [p, q], f, 2)
            accepted += 1
        # Appending f always repairs its own observation dependency.
        assert certificate(m, [p, q, f], f, 2)[0] == 0
        cases += 1
    # Independent truth-table checks of all operations and one quantifier.
    for a, b, table in product(range(16), range(16), range(16)):
        root = m.op(table, fs[a], fs[b])
        for i, state in enumerate(states):
            expected = (table >> (2*((a >> i)&1)+((b >> i)&1))) & 1
            assert m.evaluate(root, state) == expected
    for a in range(16):
        result = m.exists(fs[a], {2})
        for bit in (0, 1):
            assert m.evaluate(result, {0: bit}) == (((a >> bit)&1) | ((a >> (bit+2))&1))
    # All 15 partitions of four labelled states (restricted-growth encoding).
    partitions = [p for p in product(range(4), repeat=4)
                  if p[0] == 0 and all(p[i] <= 1+max(p[:i]) for i in range(1,4))]
    assert len(partitions) == 15
    minimality_candidates = 0
    for p, f in product(range(16), repeat=2):
        repaired = [((p >> i)&1, (f >> i)&1) for i in range(4)]
        valid_partitions = []
        for candidate in partitions:
            blocks = [{i for i in range(4) if candidate[i] == label}
                      for label in set(candidate)]
            if all(len({(p >> i)&1 for i in block}) == 1 and
                   len({(f >> i)&1 for i in block}) == 1 for block in blocks):
                valid_partitions.append(candidate)
            minimality_candidates += 1
        minimum = min(len(set(v)) for v in valid_partitions)
        minimizers = [v for v in valid_partitions if len(set(v)) == minimum]
        assert minimum == len(set(repaired)) and len(minimizers) == 1
        assert all((minimizers[0][i] == minimizers[0][j]) == (repaired[i] == repaired[j])
                   for i,j in product(range(4), repeat=2))
    # Validate relational images independently by Boolean matrix-vector products.
    rng = random.Random(20261104)
    relation_cases = 0
    for mask in [rng.getrandbits(16) for _ in range(128)]:
        relation = from_table(m, [0,1,2,3], mask)
        for f in fs:
            fy = m.compose(f, {0:m.var(1), 2:m.var(3)})
            query = m.exists(m.both(relation,fy), {1,3})
            for state in states:
                expected = any(m.evaluate(relation, {**state,1:other[0],3:other[2]}) and
                               m.evaluate(f,other) for other in states)
                assert m.evaluate(query,state) == expected
            relation_cases += 1
    m.validate()
    return {'dependency_cases': cases, 'accepted_and_synthesized': accepted,
            'repaired_cases': cases, 'binary_truth_checks': 16**3*4,
            'partition_minimality_problems': 256,
            'partition_candidates_inspected': minimality_candidates,
            'relational_image_cases': relation_cases}


def symbolic_example():
    n = 24
    m = BDD()
    x = [m.var(2*i) for i in range(n)]
    y = [m.var(2*i+1) for i in range(n)]
    p, t, u = x[:3]
    # Boolean relational image: OR over all y, not parity or a raw real sum.
    relation = m.fold([m.neg(p), t, y[0]])
    q = m.exists(m.both(relation, y[0]), set(range(1, 2*n, 2)))
    assert q == m.both(m.neg(p), t)
    bad, witness, same = certificate(m, [p], q, n)
    assert bad != 0
    observations = [p, q]
    assert certificate(m, observations, q, n)[0] == 0
    h, zs = synthesize(m, observations, q, n)
    assert h == m.both(m.neg(m.var(zs[0])), m.var(zs[1]))
    # The h above chooses zero on unreachable abstract signature (1,1).
    flipped = m.flip(q, {2})
    assert flipped == m.both(m.neg(p), m.neg(q))
    assert certificate(m, observations, flipped, n)[0] == 0
    relation2 = m.fold([m.neg(p), m.neg(t), u, y[0]])
    r = m.exists(m.both(relation2, y[0]), set(range(1, 2*n, 2)))
    bad2, witness2, _ = certificate(m, observations, r, n)
    assert bad2 != 0
    assert certificate(m, observations+[r], r, n)[0] == 0
    h2, _ = synthesize(m, observations+[r], r, n)
    # Only enumerate the 3 relevant bits, never the 24-bit state space.
    signatures = lambda obs: sorted({tuple(m.evaluate(v, {0:a, 2:b, 4:c}) for v in obs)
                                   for a,b,c in product((0,1), repeat=3)})
    classes = [len(signatures(obs)) for obs in ([p], observations, observations+[r])]
    assert classes == [2,3,4]
    m.validate()
    def compact_witness(w):
        return {'x_first_3_bits': [w.get(2*i,0) for i in range(3)],
                'x_prime_first_3_bits': [w.get(2*i+1,0) for i in range(3)],
                'remaining_bits': 'zero completion'}
    return {'state_bits': n, 'implicit_states': 2**n,
            'relation_implicit_edges': 2**(2*n-3),
            'relation_nodes': len(m.reachable([relation])),
            'query_nodes': len(m.reachable([q])),
            'initial_same_observation_nodes': len(m.reachable([same])),
            'initial_failure_nodes': len(m.reachable([bad])),
            'initial_witness': compact_witness(witness),
            'second_witness': compact_witness(witness2),
            'class_counts': classes,
            'first_readout_nodes': len(m.reachable([h])),
            'second_readout_nodes': len(m.reachable([h2])),
            'fixed_polarity_change_certified': True,
            'enumerated_full_states': 0,
            'backend': 'ordinary ROBDD operations, with no CM-specific optimization'}


def frame_checks():
    m = BDD()
    p, q, r, a, b = [m.var(2*i) for i in range(5)]
    def frame(x):
        return ((x, m.neg(x)), (m.neg(x), x))
    def multiply(c, d):
        return tuple(tuple(m.op(6, m.both(c[i][0], d[0][j]),
                                  m.both(c[i][1], d[1][j])) for j in range(2))
                     for i in range(2))
    matrices = [(v[:2], v[2:]) for v in product((0,1), repeat=4)]
    cells = 0
    for c, d in product(matrices, repeat=2):
        left = multiply(multiply(frame(p), c), frame(q))
        right = multiply(multiply(frame(q), d), frame(r))
        result = multiply(left, right)
        cancelled = multiply(multiply(frame(p), multiply(c,d)), frame(r))
        assert result == cancelled
        assert all(2 not in m.support(z) for row in result for z in row)
        cells += 4
    for c in matrices:
        lm = multiply(multiply(frame(p), c), frame(q))
        # True-first selector vectors; XOR and OR agree on disjoint selector terms.
        av, bv = (a,m.neg(a)), (b,m.neg(b))
        pairing = m.fold([m.fold([av[i],lm[i][j],bv[j]])
                          for i,j in product(range(2),repeat=2)], table=6, initial=0)
        table = sum(c[1-i][1-j] << (2*i+j) for i,j in product(range(2),repeat=2))
        assert pairing == m.op(table, m.op(9,a,p), m.op(9,b,q))
    # A hidden frame may fail an intermediate certificate even when it cancels.
    assert certificate(m, [p], q, 5)[0] != 0
    assert multiply(frame(q), frame(q)) == ((1,0),(0,1))
    gaps = []
    for k in (4,8,12):
        guards = [m.var(2*i) for i in range(k)]
        assert all(multiply(frame(g),frame(g)) == ((1,0),(0,1)) for g in guards)
        gaps.append({'independent_hidden_guards':k,
                     'classes_if_all_intermediate_entries_are_observed':2**k,
                     'classes_if_only_cancelled_outputs_are_observed':1})
    m.validate()
    return {'matched_frame_cell_equalities': cells, 'pairing_identities': 16,
            'hidden_intermediate_guard_needs_refinement': True,
            'cancelled_output_needs_no_guard_refinement': True,
            'boundary_vs_intermediate_contract_gap':gaps,
            'arithmetic': 'XOR-AND formula matrices; distinct from existential image'}


def ordering_experiment():
    rows = []
    for n in (4,8,12):
        counts = []
        for interleaved in (True,False):
            m = BDD()
            pairs = [(2*i,2*i+1) if interleaved else (i,n+i) for i in range(n)]
            eq = m.fold(m.op(9,m.var(a),m.var(b)) for a,b in pairs)
            count = len(m.reachable([eq]))
            assert count == (3*n if interleaved else 3*(2**n)-3)
            m.validate()
            counts.append(count)
        rows.append({'bits_per_copy':n, 'interleaved_nodes':counts[0],
                     'grouped_nodes':counts[1], 'observable_atoms':2**n,
                     'full_algebra_linear_decoder_min_dimension':2**n})
    return rows


def main():
    result = {'status':'PASS', 'exhaustive':exhaustive_checks(),
              'symbolic':symbolic_example(), 'frames':frame_checks(),
              'ordering_and_capacity':ordering_experiment(),
              'novelty':'No new algorithm or asymptotic advantage established.'}
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
