"""Iteration 03: local split anchors give contractible coarse posets.

Adapted from iteration_01/check_k22.py; prior files remain untouched.
Exact integral chains for realizable Q x 2 available-link diagrams.

Python standard library, with SymPy only for residual Smith normal forms.
No floats, random search, GPU, or external services.
"""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import json
import time

ROOT = Path(__file__).resolve().parent


def add(a, b, scale=1):
    for k, v in b.items():
        a[k] = a.get(k, 0) + scale * v
        if not a[k]:
            del a[k]
    return a


def boundary(chain):
    out = {}
    for simplex, v in chain.items():
        for i in range(len(simplex)):
            face = simplex[:i] + simplex[i+1:]
            add(out, {face: v * (-1)**i})
    return out


def chains(vertices, lt):
    """All nonempty chains in a finite poset, plus augmented empty face."""
    result = [()]
    def extend(s):
        for v in vertices:
            if not s or lt(s[-1], v):
                t = s + (v,)
                result.append(t)
                extend(t)
    extend(())
    return result


class Reduction:
    """Integral unit cancellation, with exact lifts and contraction records."""
    def __init__(self, simplices):
        self.original = simplices
        self.d = {s: boundary({s: 1}) if s else {} for s in simplices}
        self.lifts = {s: {s: 1} for s in simplices}
        self.steps = []
        bydim = defaultdict(set)
        for s in simplices:
            bydim[len(s)-1].add(s)
        # Lowest dimensions first; stable lexicographic pivot order.
        for q in range(0, max(bydim)+1):
            while True:
                choice = next(((s, t, u) for s in sorted(bydim[q])
                               for t, u in sorted(self.d[s].items()) if abs(u) == 1), None)
                if choice is None:
                    break
                s, t, u = choice
                ds = dict(self.d[s])
                lift = dict(self.lifts[s])
                self.steps.append((s, t, u, ds, lift))
                for r in sorted(bydim[q]):
                    if r == s:
                        continue
                    v = self.d[r].get(t, 0)
                    if v:
                        add(self.d[r], ds, -v//u)
                        add(self.lifts[r], lift, -v//u)
                for r in bydim[q+1]:
                    self.d[r].pop(s, None)
                bydim[q].remove(s)
                bydim[q-1].remove(t)
                del self.d[s], self.d[t], self.lifts[s], self.lifts[t]
        self.bydim = bydim

    def project_cycle(self, chain):
        assert not boundary(chain), "input must be an augmented cycle"
        z = dict(chain)
        fill = {}
        for s, t, u, ds, lift in self.steps:
            v = z.get(t, 0)
            if v:
                add(z, ds, -v//u)
                add(fill, lift, v//u)
            z.pop(s, None)
        lifted = {}
        for s, v in z.items():
            add(lifted, self.lifts[s], v)
        check = dict(lifted)
        add(check, boundary(fill))
        assert check == chain, "integral contraction identity failed"
        return z, fill

    def homology(self):
        if not any(self.d.values()):
            return {str(q): {'free_rank': len(v), 'torsion': []}
                    for q, v in sorted(self.bydim.items()) if v}
        # Residual matrices are typically very small after unit cancellation.
        from sympy import Matrix, ZZ
        from sympy.matrices.normalforms import smith_normal_form
        ranks = {}
        torsion = defaultdict(list)
        # Reading bydim[q-1] may create an empty defaultdict entry.
        for q, source in list(self.bydim.items()):
            ss = sorted(source)
            tt = sorted(self.bydim[q-1])
            mat = Matrix([[self.d[s].get(t, 0) for s in ss] for t in tt])
            if not tt or not ss:
                ranks[q] = 0
                continue
            diag = smith_normal_form(mat, domain=ZZ)
            entries = [abs(int(diag[i,i])) for i in range(min(diag.shape)) if diag[i,i]]
            ranks[q] = len(entries)
            torsion[q-1] = [x for x in entries if x > 1]
        out = {}
        for q, v in sorted(self.bydim.items()):
            rank = len(v) - ranks.get(q, 0) - ranks.get(q+1, 0)
            if rank or torsion[q]:
                out[str(q)] = {'free_rank': rank, 'torsion': torsion[q]}
        return out

    def dual_cocycle(self, survivor):
        """Pull an integral coordinate functional back through cancellations."""
        q = len(survivor)-1
        phi = {survivor:1}
        for s,t,u,ds,lift in reversed(self.steps):
            if len(s)-1 == q:
                phi.pop(s,None)
            if len(t)-1 == q:
                value = -sum(v*phi.get(r,0) for r,v in ds.items() if r!=t)//u
                if value: phi[t]=value
        for s in self.original:
            if len(s)-1 == q+1:
                assert sum(v*phi.get(t,0) for t,v in boundary({s:1}).items())==0
        return phi


def face_poset(facets):
    faces = set()
    for f in facets:
        for n in range(1, len(f)+1):
            faces.update(combinations(sorted(f), n))
    return sorted(faces, key=lambda f: (len(f), f))


def make_model(facets, bface, xface, name):
    faces = face_poset(facets)
    def face_label(f):
        return 'f'+'_'.join(map(str, f))
    labels = ['a', 'ap'] + [face_label(f) for f in faces] + ['y', 'yp']
    face_labels = dict(zip(labels[2:-2], map(frozenset, faces)))
    b = face_label(bface)
    x = face_label(xface)
    def qlt(u, v):
        if u == v:
            return False
        if u == 'a':
            return v not in ['a', 'ap']
        if v == 'y':
            return u not in ['y', 'yp']
        if u == 'ap':
            return v == 'yp' or (v in face_labels and face_labels[b] <= face_labels[v])
        if v == 'yp':
            return u in face_labels and face_labels[u] <= face_labels[x]
        return u in face_labels and v in face_labels and face_labels[u] < face_labels[v]
    # The two new split anchors attach only at b and x.
    # Record explicit beat-point deletions, then a least-element cone.
    active = list(labels)
    beat_steps = []
    for vertex, direction, witness in [('ap', 'up', b), ('yp', 'down', x)]:
        neighborhood = [v for v in active if qlt(vertex,v)] if direction == 'up' else [v for v in active if qlt(v,vertex)]
        assert witness in neighborhood
        assert all(v == witness or (qlt(witness,v) if direction == 'up' else qlt(v,witness)) for v in neighborhood)
        beat_steps.append({'vertex':vertex,'direction':direction,'witness':witness,'strict_neighborhood':neighborhood})
        active.remove(vertex)
    assert all(v == 'a' or qlt('a',v) for v in active)
    coarse_simplices = chains(labels, qlt)
    coarse_reduction = Reduction(coarse_simplices)
    assert coarse_reduction.homology() == {}
    pset, zset = {'a', b}, {x, 'y'}
    vertices = [(s, bit) for s in labels for bit in [0, 1]]
    missing = [('a', 0), (b, 0), (x, 1), ('y', 1)]
    available = [v for v in vertices if v not in missing]
    def lt(u, v):
        return u != v and (u[0] == v[0] or qlt(u[0], v[0])) and u[1] <= v[1]
    mixed = [c for size in [2, 3, 4] for c in combinations(missing, size)
             if any(v[1] == 0 for v in c) and any(v[1] == 1 for v in c)]
    links = {}
    reductions = {}
    for c in mixed:
        vs = [v for v in available if all(lt(v, w) or lt(w, v) for w in c)]
        ss = chains(vs, lt)
        red = Reduction(ss)
        links[c] = ss
        reductions[c] = red
        print(name, ''.join('abxy'[missing.index(v)] for v in c), len(ss), red.homology(), flush=True)
    # Interaction boundary oriented missing first, then available.
    rel = []
    for c, ss in links.items():
        rel.extend((c, s) for s in ss)
    total_d = {}
    for c, s in rel:
        out = {}
        for i in range(len(c)):
            face = c[:i]+c[i+1:]
            if face in links:
                add(out, {(face, s): (-1)**i})
        for i in range(len(s)):
            add(out, {(c, s[:i]+s[i+1:]): (-1)**(len(c)+i)})
        total_d[(c, s)] = out
    for gen, ds in total_d.items():
        dd = {}
        for t, v in ds.items():
            add(dd, total_d[t], v)
        assert not dd, ('D^2', gen)
    # Isolated nonzero V homology generator, all triple homology zero.
    four = tuple(missing)
    vr = reductions[four]
    source_basis = [(s, lift) for s, lift in vr.lifts.items() if len(s) > 0]
    result = {'name': name, 'q_size': len(labels), 'facets': facets,
              'coarse_reduced_integral_homology': coarse_reduction.homology(),
              'coarse_contractibility': {'beat_steps':beat_steps,'remaining_minimum':'a'},
              'b': b, 'x': x, 'exclusive_edges': [[p,z] for p in sorted(pset)
                   for z in sorted(zset) if qlt(p,z)],
              'links': {''.join('abxy'[missing.index(v)] for v in c): {
                  'simplex_counts_augmented': {str(q): sum(len(s)==q+1 for s in ss)
                        for q in range(-1,max(map(len,ss)))},
                  'homology': reductions[c].homology()}
                  for c, ss in links.items()},
              'relative_generators': len(rel), 'relative_D_squared_zero': True}
    cert = {}
    if len(source_basis) == 1 and not any(vr.d.values()) and all(not reductions[c].homology() for c in mixed if len(c)==3):
        s0, ccycle = source_basis[0]
        bfill = {}
        for i in range(4):
            triple = four[:i]+four[i+1:]
            zz = {s: v*(-1)**i for s, v in ccycle.items()}
            residual, fill = reductions[triple].project_cycle(zz)
            assert not residual
            bfill[triple] = fill
        hz = {c: {} for c in mixed if len(c)==2}
        for triple, fill in bfill.items():
            for i in range(3):
                edge = triple[:i]+triple[i+1:]
                if edge in hz:
                    add(hz[edge], fill, (-1)**i)
        coords = {}
        edge_boundaries = {}
        edge_duals = {}
        for edge,z in hz.items():
            assert not boundary(z)
            r, fill = reductions[edge].project_cycle(z)
            tag = ''.join('abxy'[missing.index(v)] for v in edge)
            coords[tag] = list(r.values())
            edge_boundaries[tag] = encode_chain(fill)
            edge_duals[tag] = [encode_chain(reductions[edge].dual_cocycle(s)) for s in reductions[edge].lifts]
        result['d2_coordinates'] = coords
        result['source_link_degree'] = len(s0)-1
        cert = {'source_cycle': encode_chain(ccycle),
                'triple_fillings': {''.join('abxy'[missing.index(v)] for v in c): encode_chain(z) for c,z in bfill.items()},
                'edge_cycles': {''.join('abxy'[missing.index(v)] for v in c): encode_chain(z) for c,z in hz.items()},
                'edge_boundary_corrections': edge_boundaries,
                'edge_dual_cocycles': edge_duals,
                'edge_reduced_bases': {''.join('abxy'[missing.index(v)] for v in c): [encode_chain(lift) for lift in reductions[c].lifts.values()] for c in hz}}
    # All raw chains and matrices are sparse, basis indexed, fully reproducible.
    modeldir = ROOT/'certificates'/name
    modeldir.mkdir(parents=True, exist_ok=True)
    (modeldir/'model.json').write_text(json.dumps({'labels':labels,'strict_relations':[[u,v] for u in labels for v in labels if qlt(u,v)],'missing':missing,'facets':facets},indent=2))
    (modeldir/'zigzag.json').write_text(json.dumps(cert,indent=2))
    cbasis={s:i for i,s in enumerate(coarse_simplices)}
    (modeldir/'coarse_matrix.json').write_text(json.dumps({'basis':coarse_simplices,'boundary_entries':[[cbasis[t],cbasis[s],v] for s in coarse_simplices if s for t,v in boundary({s:1}).items()]}))
    matrices = {}
    for c,ss in links.items():
        tag = ''.join('abxy'[missing.index(v)] for v in c)
        basis = {s: i for i,s in enumerate(ss)}
        matrices[tag] = {'basis': [list(s) for s in ss], 'boundary_entries': [[basis[t],basis[s],v] for s in ss if s for t,v in boundary({s:1}).items()]}
    (modeldir/'link_matrices.json').write_text(json.dumps(matrices))
    basis_rel = {s:i for i,s in enumerate(rel)}
    (modeldir/'relative_matrix.json').write_text(json.dumps({
        'basis': rel, 'degrees': [len(c)+len(s)-1 for c,s in rel],
        'boundary_entries': [[basis_rel[t],basis_rel[s],v] for s,ds in total_d.items() for t,v in ds.items()]}))
    (modeldir/'result.json').write_text(json.dumps(result,indent=2))
    return result


def encode_chain(z):
    return [{'simplex':list(s), 'coefficient':v} for s,v in sorted(z.items())]


def main():
    start=time.monotonic()
    facets = [tuple(map(int,f)) for f in ['012','013','024','035','045','125','134','145','234','235']]
    results = [make_model(facets, (0,), (0,1,2), 'rp2')]
    for k in [2, 3, 4, 5]:
        n = 3*k
        w = 3+n
        facets = []
        for j in range(n):
            u, unext = 3+j, 3+(j+1)%n
            v, vnext = j%3, (j+1)%3
            facets.extend([tuple(sorted(f)) for f in [(u,unext,vnext),(u,v,vnext),(w,u,unext)]])
        results.append(make_model(facets, (w,), tuple(sorted((w,3,4))), 'moore_k'+str(k)))
        assert results[-1]['d2_coordinates']['ay'] in [[k],[-k]]
        assert results[-1]['q_size'] == 24*k+11
    assert results[0]['d2_coordinates']['ay'] in [[2],[-2]]
    (ROOT/'checks.json').write_text(json.dumps({'models':results,'elapsed_seconds':time.monotonic()-start},indent=2))
    print('All exact checks passed', time.monotonic()-start, flush=True)


if __name__ == '__main__':
    main()
