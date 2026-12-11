"""Independent integral check from only the 17-state Hasse diagram and bit masks.

Usage: python verify_links.py path/to/witness-replay.zip
SymPy supplies the final Smith form after exact unimodular row and column operations.
"""
import hashlib
import itertools
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import sympy
from sympy import Matrix, ZZ
from sympy.matrices.normalforms import smith_normal_form


def invariants(columns):
    # Split off unit elementary divisors by integer column additions. Deleting
    # the pivot row/column then means subtracting multiples of the pivot row.
    cols = [dict(c) for c in columns if c]
    units = 0
    while True:
        pivot = next(((j, i) for j, c in enumerate(cols)
                      for i, value in c.items() if abs(value) == 1), None)
        if pivot is None:
            break
        j, i = pivot
        basis = cols.pop(j)
        for col in cols:
            coefficient = col.get(i, 0) * basis[i]
            if coefficient:
                for k, value in basis.items():
                    col[k] = col.get(k, 0) - coefficient * value
                    if not col[k]:
                        del col[k]
        units += 1
    cols = [c for c in cols if c]
    if not cols:
        return units, []
    rows = sorted(set().union(*(c.keys() for c in cols)))
    mat = Matrix([[c.get(i, 0) for c in cols] for i in rows])
    diag = smith_normal_form(mat, domain=ZZ)
    ds = [abs(int(diag[i, i])) for i in range(min(diag.shape)) if diag[i, i]]
    return units + len(ds), [v for v in ds if v != 1]


def homology(vertices, lt):
    # Generate chains directly in their unique increasing order.
    cells = [[()]]
    while cells[-1]:
        cells.append([chain + (v,) for chain in cells[-1] for v in vertices
                      if not chain or lt(chain[-1], v)])
    ranks, torsion = [0], [[]]
    for low, high in zip(cells, cells[1:]):
        ids = {chain: row for row, chain in enumerate(low)}
        cols = [{ids[s[:j] + s[j + 1:]]: (-1) ** j for j in range(len(s))}
                for s in high]
        rank, nonunits = invariants(cols)
        ranks.append(rank)
        torsion.append(nonunits)
    groups = {}
    for i, chains in enumerate(cells[:-1]):
        free = len(chains) - ranks[i] - ranks[i + 1]
        divisors = torsion[i + 1]
        if free or divisors:
            groups[str(i - 1)] = [free, divisors]
    return groups


def verify(raw):
    masks = raw['allowed_bits']
    states = sorted(masks)
    le = {(a, a) for a in states} | {tuple(e) for e in raw['covers']}
    for middle in states:
        le |= {(a, b) for a in states for b in states
               if (a, middle) in le and (middle, b) in le}
    assert all(a == b or (b, a) not in le for a, b in le)
    def before(s, t):
        return s != t and (s[0], t[0]) in le and s[1] <= t[1]
    full = list(itertools.product(states, (0, 1)))
    good = [v for v in full if v[1] in masks[v[0]]]
    missing = sorted(set(full) - set(good), key=lambda v: sum(before(w, v) for w in full))
    assert len(missing) == 4 and all(before(a, b) for a, b in zip(missing, missing[1:]))
    names = dict(zip(missing, 'abxy'))
    def link(core, universe):
        return [s for s in universe if all(before(s, c) or before(c, s) for c in core)]
    links = {}
    full_edges = {}
    for size in (2, 3, 4):
        for core in itertools.combinations(missing, size):
            if len({s[1] for s in core}) < 2:
                continue
            name = ''.join(names[s] for s in core)
            links[name] = homology(link(core, good), before)
            if size == 2:
                full_edges[name] = homology(link(core, full), before)
    a, b, x, y = [v[0] for v in missing]
    interval = [r for r in states if r not in (a, y) and (a, r) in le and (r, y) in le]
    lt = lambda s, t: s != t and (s, t) in le
    result = {'states': len(states), 'available_worlds': len(good),
              'interval_vertices': len(interval), 'interval': homology(interval, lt),
              'coarse': homology(states, lt), 'refined': homology(good, before),
              'available_links': links, 'full_edge_links': full_edges}
    assert result['states'] == 17 and result['available_worlds'] == 30
    assert result['interval_vertices'] == 13 and result['interval'] == {'1': [0, [2]]}
    assert result['coarse'] == {} and result['refined'] == {'2': [0, [2]]}
    assert len(links) == 9
    assert {k: v for k, v in links.items() if v} == {'ay': {'2': [1, []]}, 'abxy': {'1': [1, []]}}
    assert full_edges == {k: ({'2': [0, [2]]} if k == 'ay' else {'3': [1, []]})
                          for k in ('ax', 'ay', 'bx', 'by')}
    return result


if __name__ == '__main__':
    archive = Path(sys.argv[1])
    with ZipFile(archive) as z:
        source = z.read('inputs/witness/best-raw.json')
    raw = json.loads(source)
    # Positive and discriminating controls independent of the stored chain bases.
    assert homology(['a', 'b'], lambda s, t: False) == {'0': [1, []]}
    assert homology(['a', 'b'], lambda s, t: s == 'a' and t == 'b') == {}
    size, divisors = invariants([{0: 2}, {0: 1, 1: 3}])
    assert (size, divisors) == (2, [6])
    result = verify(raw)
    dual = {'covers': [[b, a] for a, b in raw['covers']],
            'allowed_bits': {s: [1 - i for i in bits] for s, bits in raw['allowed_bits'].items()}}
    assert verify(dual) == result
    print(json.dumps({'sympy': sympy.__version__, 'input_sha256': hashlib.sha256(source).hexdigest(),
                      'dual_matches': True, 'groups': result}, indent=2))
