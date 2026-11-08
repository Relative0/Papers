"""Fresh independent replay of iteration_03; writes only reviewer/.

No import of the construction or its Reduction class.  Reconstructs Q from
generating relations, calculates transitive closure, enumerates chains,
rebuilds matrices, and uses SymPy Smith normal form directly where stated.
"""
from pathlib import Path
from itertools import combinations
from collections import defaultdict
from hashlib import sha256
import json
import time
from sympy import Matrix, ZZ
from sympy.matrices.normalforms import smith_normal_form

HERE = Path(__file__).resolve().parent
NEW = HERE.parent
OLD = NEW.parent / 'iteration_01'
PRIOR2 = NEW.parent / 'iteration_02'


def add(a, b, coefficient=1):
    for s, v in b.items():
        a[s] = a.get(s, 0) + coefficient*v
        if not a[s]:
            del a[s]
    return a


def boundary(z):
    result = {}
    for simplex, coefficient in z.items():
        for j in range(len(simplex)):
            add(result, {simplex[:j]+simplex[j+1:]: coefficient*(-1)**j})
    return result


def key(s):
    return tuple(tuple(v) for v in s)


def decode(data):
    return {key(e['simplex']): e['coefficient'] for e in data}


def pairing(phi, z):
    return sum(coefficient*phi.get(s, 0) for s, coefficient in z.items())


def all_chains(vertices, less):
    result = {()}
    stack = [()]
    while stack:
        s = stack.pop()
        for v in vertices:
            if not s or less(s[-1], v):
                t = s+(v,)
                assert t not in result
                result.add(t)
                stack.append(t)
    return result


def raw_homology(basis, degrees, differential):
    """Each differential Smith form yields torsion and ranks over Z.

    Torsion of coker(d_(q+1)) equals torsion H_q because im(d_q) is
    free and 0 -> H_q -> coker(d_(q+1)) -> im(d_q) -> 0 splits.
    """
    groups = defaultdict(list)
    for i, q in enumerate(degrees):
        groups[q].append(i)
    smith = {}
    for q in sorted(list(groups)):
        ss, tt = groups[q], groups[q-1]
        if not ss or not tt:
            smith[q] = {'rank': 0, 'nonunits': []}
            continue
        rows = {i: n for n, i in enumerate(tt)}
        mat = Matrix.zeros(len(tt), len(ss))
        for j, s in enumerate(ss):
            for i, v in differential[s].items():
                mat[rows[i], j] = v
        snf = smith_normal_form(mat, domain=ZZ)
        diagonal = [abs(int(snf[i,i])) for i in range(min(snf.shape)) if snf[i,i]]
        smith[q] = {'rank': len(diagonal), 'nonunits': [d for d in diagonal if d>1]}
    homology = {}
    for q in sorted(groups):
        free = len(groups[q])-smith.get(q,{}).get('rank',0)-smith.get(q+1,{}).get('rank',0)
        torsion = smith.get(q+1,{}).get('nonunits',[])
        assert free >= 0
        if free or torsion:
            homology[q] = {'free_rank': free, 'torsion': torsion}
    return {'homology': homology, 'smith': smith,
            'chain_ranks': {q:len(v) for q,v in groups.items() if v}}


def chain_differential(ss):
    lookup = {s:i for i,s in enumerate(ss)}
    return {j:{lookup[t]:v for t,v in boundary({s:1}).items()} for j,s in enumerate(ss)}


def audit(name):
    directory = NEW/'certificates'/name
    model = json.loads((directory/'model.json').read_text())
    stored = json.loads((directory/'result.json').read_text())
    links = json.loads((directory/'link_matrices.json').read_text())
    rel = json.loads((directory/'relative_matrix.json').read_text())
    coarse = json.loads((directory/'coarse_matrix.json').read_text())
    zigzag = json.loads((directory/'zigzag.json').read_text())
    facets = model['facets']
    faces = {tuple(sorted(s)) for f in facets for size in range(1,len(f)+1)
             for s in combinations(f,size)}
    f_names = {'f'+'_'.join(map(str,s)):frozenset(s) for s in faces}
    vertices = set(f_names)|{'a','ap','y','yp'}
    assert vertices == set(model['labels'])
    b, x = stored['b'], stored['x']
    assert len(f_names[b]) == 1 and len(f_names[x]) == 3
    assert f_names[b] < f_names[x]
    # Independent definition: only these generating relations, then closure.
    relation = {(s,t) for s in f_names for t in f_names if f_names[s]<f_names[t]}
    relation.update(('a',s) for s in f_names)
    relation.update((s,'y') for s in f_names)
    relation.update([('ap',b),(x,'yp')])
    for middle in sorted(vertices):
        lower = [u for u in vertices if (u,middle) in relation]
        upper = [v for v in vertices if (middle,v) in relation]
        relation.update((u,v) for u in lower for v in upper)
    assert not any((s,s) in relation for s in vertices)
    assert relation == set(map(tuple,model['strict_relations']))
    # Check all pairs explicitly, including preservation and pointwise comparisons.
    maps = [{s:s for s in vertices},
            {s:(b if s=='ap' else s) for s in vertices},
            {s:(b if s=='ap' else x if s=='yp' else s) for s in vertices},
            {s:'a' for s in vertices}]
    le = lambda u,v:u==v or (u,v) in relation
    assert all(le(f[u],f[v]) for f in maps for u,v in relation)
    assert all(le(maps[0][s],maps[1][s]) for s in vertices)
    assert all(le(maps[2][s],maps[1][s]) for s in vertices)
    assert all(le(maps[3][s],maps[2][s]) for s in vertices)
    miss = list(map(tuple,model['missing']))
    assert miss == [('a',0),(b,0),(x,1),('y',1)]
    assert {(p,z) for p in ['a',b] for z in [x,'y'] if (p,z) in relation} == {
        ('a',x),('a','y'),(b,x),(b,'y')}
    availability = [(s,i) for s in vertices for i in [0,1] if (s,i) not in miss]
    less = lambda u,v:u!=v and u[1]<=v[1] and le(u[0],v[0])
    tag_vertex = dict(zip('abxy',miss))
    expected_tags = {'ax','ay','bx','by','abx','aby','axy','bxy','abxy'}
    assert set(links) == expected_tags
    link_basis = {}
    for tag, data in links.items():
        core = [tag_vertex[c] for c in tag]
        vs = [v for v in availability if all(less(v,w) or less(w,v) for w in core)]
        ss = all_chains(vs,less)
        saved = list(map(key,data['basis']))
        assert ss == set(saved) and len(ss)==len(saved)
        differential = chain_differential(saved)
        assert {(i,j,v) for j,d in differential.items() for i,v in d.items()} == set(map(tuple,data['boundary_entries']))
        link_basis[tag] = ss
    # Literal equality includes link bases, differentials and inclusion-by-identity.
    byte_equality = {}
    for file in ['link_matrices.json','relative_matrix.json','zigzag.json']:
        byte_equality[file] = (directory/file).read_bytes()==(OLD/'certificates'/name/file).read_bytes()
        assert byte_equality[file]
    coarse_basis = all_chains(vertices,lambda u,v:(u,v) in relation)
    saved_coarse = list(map(tuple,coarse['basis']))
    assert coarse_basis == set(saved_coarse) and len(coarse_basis)==len(saved_coarse)
    coarse_d = chain_differential(saved_coarse)
    assert {(i,j,v) for j,d in coarse_d.items() for i,v in d.items()} == set(map(tuple,coarse['boundary_entries']))
    rb = [(key(c),key(s)) for c,s in rel['basis']]
    rlookup = {z:i for i,z in enumerate(rb)}
    assert len(rlookup)==len(rb)
    assert set(rb)=={(tuple(tag_vertex[t] for t in tag),s) for tag,ss in link_basis.items() for s in ss}
    rd = {}
    for j,(core,s) in enumerate(rb):
        d = {}
        for i in range(len(core)):
            t = (core[:i]+core[i+1:],s)
            if t in rlookup:
                d[rlookup[t]]=(-1)**i
        for t,v in boundary({s:1}).items():
            d[rlookup[(core,t)]]=(-1)**len(core)*v
        rd[j]=d
        assert rel['degrees'][j]==len(core)+len(s)-1
    assert {(i,j,v) for j,d in rd.items() for i,v in d.items()} == set(map(tuple,rel['boundary_entries']))
    for d in rd.values():
        dd = {}
        for i,v in d.items():
            add(dd,rd[i],v)
        assert not dd
    source = decode(zigzag['source_cycle'])
    assert set(source)<=link_basis['abxy'] and not boundary(source)
    vset = {s[0] for s in link_basis['abxy'] if len(s)==1}
    edges = [s for s in link_basis['abxy'] if len(s)==2]
    assert max(map(len,link_basis['abxy']))==2 and len(vset)==len(edges)==6
    reached = {next(iter(vset))}
    for _ in vset:
        for u,v in edges:
            if u in reached or v in reached:
                reached.update([u,v])
    assert reached==vset and set(map(abs,source.values()))=={1}
    fills = {tag:decode(data) for tag,data in zigzag['triple_fillings'].items()}
    for tag,sign in zip(['abx','aby','axy','bxy'],[-1,1,-1,1]):
        assert set(fills[tag])<=link_basis[tag]
        assert boundary(fills[tag])=={s:sign*v for s,v in source.items()}
    horizontal = {'abx':{'bx':1,'ax':-1},'aby':{'by':1,'ay':-1},
                  'axy':{'ax':1,'ay':-1},'bxy':{'bx':1,'by':-1}}
    images = {tag:{} for tag in ['ax','ay','bx','by']}
    for tag,z in fills.items():
        for edge,sign in horizontal[tag].items():
            add(images[edge],z,sign)
    for edge,z in images.items():
        assert z==decode(zigzag['edge_cycles'][edge]) and not boundary(z)
        generators = [decode(g) for g in zigzag['edge_reduced_bases'][edge]]
        duals = [decode(phi) for phi in zigzag['edge_dual_cocycles'][edge]]
        assert len(generators)==len(duals)==(1 if edge=='ay' else 0)
        correction = decode(zigzag['edge_boundary_corrections'][edge])
        assert set(correction)<=link_basis[edge]
        rebuilt = boundary(correction)
        coords = []
        for generator,phi in zip(generators,duals):
            assert set(generator)<=link_basis[edge] and set(phi)<=link_basis[edge]
            assert not boundary(generator) and pairing(phi,generator)==1
            assert all(pairing(phi,boundary({s:1}))==0 for s in link_basis[edge] if len(s)==4)
            coefficient = pairing(phi,z)
            coords.append(coefficient)
            add(rebuilt,generator,coefficient)
        assert rebuilt==z and coords==stored['d2_coordinates'][edge]
    result = {'coarse_states':len(vertices),'coarse_generating_relations_verified':True,
              'coarse_order_homotopy_to_constant_verified':True,
              'coarse_raw_chain_matrix_verified':True,'exact_exclusive_K22':True,
              'all_nine_raw_link_matrices_verified':True,
              'whole_relative_matrix_verified':True,'relative_D_squared_zero':True,
              'primitive_source_and_target_verified':True,
              'integer_signed_fillings_and_boundaries_verified':True,
              'byte_identity_to_iteration01':byte_equality,
              'signed_d2':stored['d2_coordinates']['ay']}
    if name=='rp2':
        result['coarse_raw_smith'] = raw_homology(saved_coarse,[len(s)-1 for s in saved_coarse],coarse_d)
        assert result['coarse_raw_smith']['homology']=={}
        result['links_raw_smith'] = {}
        for tag,data in links.items():
            saved = list(map(key,data['basis']))
            raw = raw_homology(saved,[len(s)-1 for s in saved],chain_differential(saved))
            expected_homology = {int(q):v for q,v in stored['links'][tag]['homology'].items()}
            assert raw['homology']==expected_homology
            result['links_raw_smith'][tag]=raw
        result['relative_raw_smith'] = raw_homology(rb,rel['degrees'],rd)
        assert result['relative_raw_smith']['homology']=={4:{'free_rank':0,'torsion':[2]}}
    return result


def hashes(directory):
    return {str(p.relative_to(directory)):sha256(p.read_bytes()).hexdigest()
            for p in directory.rglob('*') if p.is_file()}


def main():
    before = {'iteration01':hashes(OLD),'iteration02':hashes(PRIOR2)}
    start = time.monotonic()
    models = {}
    for name in ['rp2','moore_k2','moore_k3','moore_k4','moore_k5']:
        models[name]=audit(name)
        print(name,'verified',models[name]['signed_d2'],flush=True)
    assert before == {'iteration01':hashes(OLD),'iteration02':hashes(PRIOR2)}
    result = {'models':models,'prior_iterations_unchanged_during_audit':True,
              'elapsed_seconds':time.monotonic()-start}
    (HERE/'audit-results.json').write_text(json.dumps(result,indent=2))
    print('All independent checks passed',result['elapsed_seconds'],flush=True)


if __name__=='__main__':
    main()
