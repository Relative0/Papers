"""Independent low-degree replay, deriving d1 from graph fundamental cycles."""
from pathlib import Path
from collections import defaultdict, deque
import json,runpy,time
from sympy import Matrix, ZZ
from sympy.matrices.normalforms import smith_normal_form

HERE=Path(__file__).resolve().parent
u=runpy.run_path(str(HERE/'audit_certificates.py'),run_name='utilities')
key,add,bd,decode,dot=[u[s] for s in ['key','add','bd','decode','dot']]

def snf(M):
    S=smith_normal_form(M,domain=ZZ)
    d=[abs(int(S[i,i])) for i in range(min(S.shape)) if S[i,i]]
    return {'rank':len(d),'nonunits':[v for v in d if v>1]}

def allchains(vertices,lt):
    result={()}; todo=[()]
    while todo:
        s=todo.pop()
        for v in vertices:
            if not s or lt(s[-1],v):
                t=s+(v,); result.add(t); todo.append(t)
    return result

def fundamental_cycles(ss):
    vertices=[s[0] for s in ss if len(s)==1]
    parent={v:v for v in vertices}; tree=defaultdict(list); result=[]
    def find(v):
        while parent[v]!=v: v=parent[v]
        return v
    for edge in sorted(s for s in ss if len(s)==2):
        a,b=edge
        if find(a)!=find(b):
            parent[find(a)]=find(b)
            tree[a].append((b,edge,1)); tree[b].append((a,edge,-1))
        else:
            queue=deque([a]); prev={a:None}
            while queue and b not in prev:
                v=queue.popleft()
                for w,e,sgn in tree[v]:
                    if w not in prev: prev[w]=(v,e,sgn); queue.append(w)
            c={edge:1}; v=b
            while v!=a:
                old,e,sgn=prev[v]; add(c,{e:-sgn}); v=old
            assert not bd(c); result.append(c)
    return result

def run(name):
    p=HERE.parent/'examples'/name
    model=json.loads((p/'model.json').read_text())
    raw=json.loads((p/'link_matrices.json').read_text())
    cert=json.loads((p/'certificate.json').read_text())
    result=json.loads((p/'result.json').read_text())
    order=set(map(tuple,model['strict_order'])); labels=model['states']; profile=model['availability']
    assert all(s!=t for s,t in order)
    assert all((s,t) in order for s,m in order for n,t in order if m==n)
    P={s for s in labels if profile[s]==[1]}; Z={s for s in labels if profile[s]==[0]}
    assert {(s,t) for s in P for t in Z if (s,t) in order}=={('a','x'),('a','y'),('b','x'),('b','y')}
    av=[(s,i) for s in labels for i in profile[s]]
    missing=[(s,i) for s in labels for i in [0,1] if i not in profile[s]]
    def lt(s,t): return s!=t and s[1]<=t[1] and (s[0]==t[0] or (s[0],t[0]) in order)
    mixed=[c for c in allchains(missing,lt) if any(v[1]==0 for v in c) and any(v[1]==1 for v in c)]
    assert len(mixed)==9
    links={}
    for core in mixed:
        tag=''.join(s for s,i in core)
        vertices=[v for v in av if all(lt(v,w) or lt(w,v) for w in core)]
        ss=allchains(vertices,lt); links[tag]=ss
        assert ss==set(map(key,raw[tag]['basis']))
        lookup={key(s):i for i,s in enumerate(raw[tag]['basis'])}
        assert {(lookup[t],lookup[s],v) for s in ss if s for t,v in bd({s:1}).items()}==set(map(tuple,raw[tag]['boundary_entries']))
    c=decode(cert['source_cycle'])
    assert c=={(('b',1),):1,(('x',0),):-1}
    fills={t:decode(z) for t,z in cert['fillings'].items()}
    for t,s in zip(['abx','aby','axy','bxy'],[-1,1,-1,1]):
        assert set(fills[t])<=links[t] and bd(fills[t])=={e:s*v for e,v in c.items()}
    h={'abx':{'bx':1,'ax':-1},'aby':{'by':1,'ay':-1},'axy':{'ax':1,'ay':-1},'bxy':{'bx':1,'by':-1}}
    edges={e:{} for e in ['ax','ay','bx','by']}
    for t,z in fills.items():
        for e,s in h[t].items(): add(edges[e],z,s)
    assert all(z==decode(cert['edge_cycles'][e]) and not bd(z) for e,z in edges.items())
    gens=list(map(decode,cert['target_basis'])); phis=list(map(decode,cert['target_duals']))
    assert len(gens)==len(phis)
    low_homology={}
    for tag,ss in links.items():
        edges_basis=sorted(s for s in ss if len(s)==2)
        triangles=sorted(s for s in ss if len(s)==3)
        edge_index={s:i for i,s in enumerate(edges_basis)}
        boundary2=Matrix.zeros(len(edges_basis),len(triangles))
        for j,t in enumerate(triangles):
            for e,v0 in bd({t:1}).items(): boundary2[edge_index[e],j]=v0
        info=snf(boundary2)
        graph_cycles=fundamental_cycles(ss)
        h1rank=len(graph_cycles)-info['rank']
        vertices=sum(len(s)==1 for s in ss)
        components=len(graph_cycles)-len(edges_basis)+vertices
        low_homology[tag]={'H0_rank':components,'H1_rank':h1rank,'H1_torsion':info['nonunits']}
        if tag in ['abx','aby','axy','bxy']: assert components==1
        if tag in ['ax','by','bx']: assert h1rank==0 and not info['nonunits']
        if tag=='ay': assert h1rank==len(gens) and not info['nonunits']
    for i,g in enumerate(gens):
        assert not bd(g) and set(g)<=links['ay']
        for j,phi in enumerate(phis): assert dot(phi,g)==int(i==j)
    for phi in phis:
        assert set(phi)<=links['ay']
        assert all(dot(phi,bd({s:1}))==0 for s in links['ay'] if len(s)==3)
    v=Matrix([dot(phi,edges['ay']) for phi in phis])
    assert list(v)==result['secondary_before_quotient']
    rebuilt=bd(decode(cert['target_boundary_correction']))
    for g,s in zip(gens,list(v)): add(rebuilt,g,int(s))
    assert rebuilt==edges['ay']
    # Fundamental cycles span the integral cycle lattice of each graph.
    # Target cocycles annihilate triangle boundaries, hence their images
    # generate precisely the induced homology-image lattice.
    cols=[]
    for triple in ['aby','axy']:
        for cycle in fundamental_cycles(links[triple]):
            cols.append([-dot(phi,cycle) for phi in phis])
    D=Matrix(len(gens),len(cols),lambda i,j:cols[j][i])
    old=Matrix(result['d1_shape'][0],result['d1_shape'][1],lambda i,j:result['d1_matrix'][i][j])
    d=snf(D); dold=snf(old); both=snf(D.row_join(old))
    assert d['rank']==dold['rank']==both['rank']
    assert d['nonunits']==dold['nonunits']==[]
    # Saturated lattices with the same rational span are identical.
    post=snf(D.row_join(v)); assert not post['nonunits']
    scalar=result['signed_scalar_rank_one']
    if scalar is not None:
        f=Matrix([result['primitive_quotient_functional']])
        assert f*D==Matrix.zeros(1,D.cols)
        assert int((f*v)[0])==scalar and scalar in [-1,0,1]
    return {'allowed_poset_and_all_links_verified':True,'primitive_target_dual_basis_verified':True,
            'signed_integer_fillings_verified':True,'d1_rederived_from_fundamental_cycles':True,
            'published_and_rederived_d1_lattices_equal':True,'d1_image_rank':d['rank'],
            'raw_low_degree_link_homology':low_homology,
            'E2_target_rank':len(gens)-d['rank'],'target_after_d2_has_no_torsion':True,
            'signed_scalar_rank_one':scalar}

if __name__=='__main__':
    start=time.monotonic()
    names=['non_capped_unit','nontrivial_d1_with_isolates','rank_one_zero','higher_rank_primitive']
    result={n:run(n) for n in names}
    (HERE/'low-degree-audit-results.json').write_text(json.dumps({'models':result,'elapsed_seconds':time.monotonic()-start},indent=2))
    print(json.dumps(result,indent=2))
