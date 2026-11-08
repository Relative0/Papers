"""Independent reviewer replay. Reads iteration_01, writes only reviewer/.
Checks raw poset faces, all relative matrix entries, D^2, primitive source,
and target cocycle/boundary certificates. Uses raw Smith only for RP2.
"""
from pathlib import Path
from itertools import combinations
from collections import defaultdict
from hashlib import sha256
import json
import time
from sympy import Matrix, ZZ
from sympy.matrices.normalforms import smith_normal_form

HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/'iteration_01'

def key(z): return tuple(tuple(v) for v in z)
def add(a,b,t=1):
    for s,v in b.items():
        a[s]=a.get(s,0)+t*v
        if a[s]==0: del a[s]
def bd(z):
    a={}
    for s,v in z.items():
        for i in range(len(s)): add(a,{s[:i]+s[i+1:]:v*(-1)**i})
    return a
def decode(z): return {key(t['simplex']):t['coefficient'] for t in z}
def dot(phi,z): return sum(phi.get(s,0)*v for s,v in z.items())

def audit(name):
    p=OLD/'certificates'/name
    model=json.loads((p/'model.json').read_text())
    matrices=json.loads((p/'link_matrices.json').read_text())
    rel=json.loads((p/'relative_matrix.json').read_text())
    cert=json.loads((p/'zigzag.json').read_text())
    result=json.loads((p/'result.json').read_text())
    faces={tuple(sorted(face)) for facet in model['facets'] for r in range(1,len(facet)+1) for face in combinations(facet,r)}
    expected={'f'+'_'.join(map(str,f)) for f in faces}|{'a','ap','y','yp'}
    assert set(model['labels'])==expected
    order=set(map(tuple,model['strict_relations']))
    face_names={s:frozenset(map(int,s[1:].split('_'))) for s in expected if s.startswith('f')}
    expected_order={(s,t) for s in expected for t in expected if s!=t and (
        s in {'a','ap'} and t not in {'a','ap'} or
        t in {'y','yp'} and s not in {'y','yp'} or
        s in face_names and t in face_names and face_names[s]<face_names[t])}
    assert order==expected_order
    miss=list(map(tuple,model['missing']))
    av=[(s,i) for s in expected for i in (0,1) if (s,i) not in miss]
    def lt(s,t): return s!=t and s[1]<=t[1] and (s[0]==t[0] or (s[0],t[0]) in order)
    tags={c:v for c,v in zip('abxy',miss)}
    basis={}
    for tag,data in matrices.items():
        core=[tags[c] for c in tag]
        vs=[v for v in av if all(lt(v,w) or lt(w,v) for w in core)]
        allchains={()}
        stack=[()]
        while stack:
            s=stack.pop()
            for v in vs:
                if not s or lt(s[-1],v):
                    t=s+(v,)
                    allchains.add(t); stack.append(t)
        basis[tag]=allchains
        assert allchains==set(map(key,data['basis']))
        lookup={key(s):i for i,s in enumerate(data['basis'])}
        entry={(lookup[t],lookup[s],v) for s in allchains if s for t,v in bd({s:1}).items()}
        assert entry==set(map(tuple,data['boundary_entries']))
    relbasis=[(key(c),key(s)) for c,s in rel['basis']]
    lookup={z:i for i,z in enumerate(relbasis)}
    assert len(lookup)==len(relbasis)
    assert set(relbasis)=={(tuple(tags[c] for c in tag),s) for tag,ss in basis.items() for s in ss}
    ed={}
    for j,(c,s) in enumerate(relbasis):
        d={}
        for i in range(len(c)):
            t=(c[:i]+c[i+1:],s)
            if t in lookup: d[lookup[t]]=(-1)**i
        for t,v in bd({s:1}).items(): d[lookup[(c,t)]]=(-1)**len(c)*v
        ed[j]=d
        assert rel['degrees'][j]==len(c)+len(s)-1
    assert {(i,j,v) for j,d in ed.items() for i,v in d.items()}==set(map(tuple,rel['boundary_entries']))
    for j,d in ed.items():
        dd={}
        for i,v in d.items(): add(dd,ed[i],v)
        assert not dd
    c=decode(cert['source_cycle'])
    assert set(c)<=basis['abxy'] and not bd(c)
    verts={s[0] for s in basis['abxy'] if len(s)==1}
    edges=[s for s in basis['abxy'] if len(s)==2]
    assert len(edges)==len(verts)==6 and max(map(len,basis['abxy']))==2
    reached={next(iter(verts))}
    for _ in verts:
        for u,v in edges:
            if u in reached or v in reached: reached.update([u,v])
    assert reached==verts and set(map(abs,c.values()))=={1}
    fills={t:decode(z) for t,z in cert['triple_fillings'].items()}
    for t,sgn in zip(['abx','aby','axy','bxy'],[-1,1,-1,1]):
        assert set(fills[t])<=basis[t]
        assert bd(fills[t])=={s:sgn*v for s,v in c.items()}
    h={'abx':{'bx':1,'ax':-1},'aby':{'by':1,'ay':-1},'axy':{'ax':1,'ay':-1},'bxy':{'bx':1,'by':-1}}
    images={e:{} for e in ['ax','ay','bx','by']}
    for t,z in fills.items():
        for e,sgn in h[t].items(): add(images[e],z,sgn)
    scalar=[]
    for e,z in images.items():
        assert z==decode(cert['edge_cycles'][e]) and not bd(z)
        gens=[decode(g) for g in cert['edge_reduced_bases'][e]]
        phis=[decode(g) for g in cert['edge_dual_cocycles'][e]]
        assert len(gens)==len(phis)==(1 if e=='ay' else 0)
        correction=decode(cert['edge_boundary_corrections'][e])
        assert set(correction)<=basis[e]
        rebuilt=bd(correction)
        coords=[]
        for g,phi in zip(gens,phis):
            assert set(g)<=basis[e] and set(phi)<=basis[e]
            assert not bd(g) and dot(phi,g)==1
            assert all(dot(phi,bd({s:1}))==0 for s in basis[e] if len(s)==4)
            k=dot(phi,z); coords.append(k); add(rebuilt,g,k)
        assert rebuilt==z and coords==result['d2_coordinates'][e]
        if e=='ay': scalar=coords
    out={'coarse_states':len(expected),'faces_and_poset_exact':True,'nine_links_and_boundaries_exact':True,
         'full_relative_matrix_exact':True,'relative_D_squared_zero':True,'source_primitive_hexagon':True,
         'integer_fillings_and_target_primitive_duals':True,'signed_d2':scalar}
    if name=='rp2':
        groups=defaultdict(list)
        for i,q in enumerate(rel['degrees']): groups[q].append(i)
        invariants={}
        for q,ss in sorted(groups.items()):
            tt=groups[q-1]
            if not tt: invariants[q]=[]; continue
            ri={i:n for n,i in enumerate(tt)}
            mat=Matrix.zeros(len(tt),len(ss))
            for j,s in enumerate(ss):
                for i,v in ed[s].items(): mat[ri[i],j]=v
            snf=smith_normal_form(mat,domain=ZZ)
            diag=[abs(int(snf[i,i])) for i in range(min(snf.shape)) if snf[i,i]]
            invariants[q]=diag
        out['relative_smith']={q:{'rank':len(d),'nonunits':[v for v in d if v>1]} for q,d in invariants.items()}
        assert out['relative_smith'][5]['nonunits']==[2]
        assert all(not d['nonunits'] for q,d in out['relative_smith'].items() if q!=5)
    return out

def main():
    before={str(f.relative_to(OLD)):sha256(f.read_bytes()).hexdigest() for f in OLD.rglob('*') if f.is_file()}
    t=time.monotonic()
    result={n:audit(n) for n in ['rp2','moore_k2','moore_k3','moore_k4','moore_k5']}
    after={str(f.relative_to(OLD)):sha256(f.read_bytes()).hexdigest() for f in OLD.rglob('*') if f.is_file()}
    assert before==after
    (HERE/'audit-results.json').write_text(json.dumps({'models':result,'iteration01_unchanged':True,'elapsed_seconds':time.monotonic()-t},indent=2))
    print(json.dumps(result,indent=2))

if __name__=='__main__': main()
