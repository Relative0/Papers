"""Exact realizable low-degree examples, including nonzero d1 quotients.
Reads iteration_01 utilities without invoking their writing entry points.
All output is new iteration_02 data. No network or Git commands.
"""
from pathlib import Path
from itertools import combinations
from collections import defaultdict
from functools import reduce
from math import gcd,lcm
import json,runpy,time
from sympy import Matrix,ZZ
from sympy.matrices.normalforms import smith_normal_form

ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'iteration_01'
util=runpy.run_path(str(OLD/'check_k22.py'),run_name='read_only_utilities')
Reduction,chains,bd,add,enc=(util[k] for k in ['Reduction','chains','boundary','add','encode_chain'])
audit=runpy.run_path(str(OLD/'verify_certificates.py'),run_name='read_only_verifier')

def snf_info(M):
    S=smith_normal_form(M,domain=ZZ)
    nz=[abs(int(S[i,i])) for i in range(min(S.shape)) if S[i,i]]
    return {'rank':len(nz),'nonzero_invariant_factors':nz,'cokernel_free_rank':M.rows-len(nz),
            'cokernel_torsion':[v for v in nz if v>1]}

def model(name,nd=1,nb=1,nl=1,nu=1,bridge=False,extra=0,isolates=False):
    D=['d'+str(i) for i in range(nd)]; B=['t'+str(i) for i in range(nb)]
    L=['l'+str(i) for i in range(nl)]; U=['u'+str(i) for i in range(nu)]
    E=['c'+str(i) for i in range(extra)]
    labels=['a','b','x','y']+D+B+L+U+E
    order={('a','b'),('b','x'),('x','y')}
    for d in D: order.update([('a',d),(d,'x')])
    for t in B: order.update([('b',t),(t,'y')])
    for l in L: order.add((l,'b'))
    for u in U: order.add(('x',u))
    for e in E: order.update([('a',e),(e,'y')])
    if bridge: order.add((D[0],B[0]))
    while True:
        new=order|{(s,t) for s,m in order for n,t in order if m==n}
        if new==order: break
        order=new
    assert not any(s==t for s,t in order)
    profile={s:[0,1] for s in labels}
    for s in ['a','b']: profile[s]=[1]
    for s in ['x','y']: profile[s]=[0]
    if isolates:
        profile[L[-1]]=[0]; profile[U[-1]]=[1]
    P={s for s in labels if profile[s]==[1]}; Z={s for s in labels if profile[s]==[0]}
    exclusive=sorted((p,z) for p in P for z in Z if (p,z) in order)
    assert exclusive==[('a','x'),('a','y'),('b','x'),('b','y')]
    available=[(s,i) for s in labels for i in profile[s]]
    missing=[(s,i) for s in labels for i in [0,1] if i not in profile[s]]
    def lt(v,w): return v!=w and (v[0]==w[0] or (v[0],w[0]) in order) and v[1]<=w[1]
    fullcores=[s for s in chains(missing,lt) if any(v[1]==0 for v in s) and any(v[1]==1 for v in s)]
    assert len(fullcores)==9
    cores={''.join(v[0] for v in s):s for s in fullcores}
    links={}; reds={}; hom={}; raw={}
    for tag,core in cores.items():
        vertices=[v for v in available if all(lt(v,w) or lt(w,v) for w in core)]
        ss=chains(vertices,lt); links[tag]=ss; reds[tag]=Reduction(ss)
        hom[tag]=reds[tag].homology()
        assert not any(reds[tag].d.values()), 'examples expected to reduce to free zero-differential complexes'
        inds={s:i for i,s in enumerate(ss)}
        raw[tag]={'basis':ss,'boundary_entries':[(inds[t],inds[s],v) for s in ss if s for t,v in bd({s:1}).items()]}
        assert audit['raw_smith'](ss,[len(s)-1 for s in ss],raw[tag]['boundary_entries'])['homology']==hom[tag]
    assert set(links['abxy'])=={(),(('b',1),),(('x',0),)}
    for triple in ['abx','aby','axy','bxy']: assert '0' not in hom[triple]
    for edge in ['ax','by','bx']: assert '1' not in hom[edge]
    # Verify every horizontal map is the actual simplicial inclusion.
    for tag,core in cores.items():
        for i in range(len(core)):
            face=core[:i]+core[i+1:]; ftag=''.join(v[0] for v in face)
            if ftag in links: assert set(links[tag])<=set(links[ftag])
    target_keys=[s for s in reds['ay'].lifts if len(s)==2]
    columns=[]; column_names=[]
    hspec={'abx':{'bx':1,'ax':-1},'aby':{'by':1,'ay':-1},'axy':{'ax':1,'ay':-1},'bxy':{'bx':1,'by':-1}}
    for triple in ['abx','aby','axy','bxy']:
        for s,g in reds[triple].lifts.items():
            if len(s)!=2: continue
            if 'ay' in hspec[triple]:
                proj,_=reds['ay'].project_cycle(g)
                col=[hspec[triple]['ay']*proj.get(t,0) for t in target_keys]
            else: col=[0]*len(target_keys)
            columns.append(col); column_names.append([triple,s])
    D1=Matrix(len(target_keys),len(columns),lambda i,j:columns[j][i])
    c={(('b',1),):1,(('x',0),):-1}
    fills={}
    for tag,sign in zip(['abx','aby','axy','bxy'],[-1,1,-1,1]):
        rem,fill=reds[tag].project_cycle({s:sign*v for s,v in c.items()})
        assert not rem; fills[tag]=fill
    hz={e:{} for e in ['ax','ay','bx','by']}
    for t,fill in fills.items():
        for e,sign in hspec[t].items(): add(hz[e],fill,sign)
    for z in hz.values(): assert not bd(z)
    residual,boundary_correction=reds['ay'].project_cycle(hz['ay'])
    v=Matrix([residual.get(t,0) for t in target_keys])
    quotient=snf_info(D1); after=snf_info(D1.row_join(v))
    assert not quotient['cokernel_torsion'] and not after['cokernel_torsion']
    functional=None; scalar=None
    if quotient['cokernel_free_rank']==1:
        f=D1.T.nullspace()[0]
        denominator=lcm(*[int(t.q) for t in f])
        integers=[int(t*denominator) for t in f]
        divisor=reduce(gcd,integers)
        functional=[t//divisor for t in integers]
        scalar=int((Matrix([functional])*v)[0])
        assert scalar in [-1,0,1]
    # Direct connected-component quotient from the proof, computed independently.
    C=D+B+E; parent={s:s for s in C}
    def find(s):
        while parent[s]!=s: s=parent[s]
        return s
    def union(s,t): parent[find(s)]=find(t)
    for s,t in order:
        if s in parent and t in parent: union(s,t)
    components={s:find(s) for s in C}
    overlap=bool({components[d] for d in D}&{components[t] for t in B})
    component_names=sorted(set(components.values()))
    def crossing(z):
        v={t:0 for t in component_names}
        for edge,coef in z.items():
            assert len(edge)==2
            s,t=edge
            if s[1]==0 and t[1]==1:
                assert s[0] in components and t[0] in components
                assert components[s[0]]==components[t[0]]
                v[components[s[0]]]+=coef
        return [v[t] for t in component_names]
    for simplex in links['ay']:
        if len(simplex)==3: assert not any(crossing(bd({simplex:1})))
    crossing_basis=[crossing(reds['ay'].lifts[s]) for s in target_keys]
    crossing_matrix=Matrix(len(component_names)-1,len(target_keys),lambda i,j:crossing_basis[j][i])
    assert snf_info(crossing_matrix)['nonzero_invariant_factors']==[1]*len(target_keys)
    actual_crossing=crossing(hz['ay']); assert sum(actual_crossing)==0
    if not overlap:
        d_components={components[d] for d in D}
        dual=[int(t in d_components) for t in component_names]
        assert sum(a*b for a,b in zip(dual,actual_crossing))==1
        dual_on_basis=Matrix([[sum(a*b for a,b in zip(dual,v)) for v in crossing_basis]])
        assert dual_on_basis*D1==Matrix.zeros(1,D1.cols)
    for group in [D,B]:
        for s in group[1:]: union(group[0],s)
    component_rank=len({find(s) for s in C})-1
    assert quotient['cokernel_free_rank']==component_rank
    assert (after['rank']-quotient['rank']==0)==overlap
    out={'name':name,'q_size':len(labels),'exclusive_edges':exclusive,
         'isolated_exclusive_states':sorted((P|Z)-{'a','b','x','y'}),'mixed_cores':sorted(cores),
         'link_homology':hom,'d1_matrix':D1.tolist(),'d1_shape':list(D1.shape),'d1_columns':column_names,
         'secondary_before_quotient':list(v),'E2_target':quotient,'target_mod_secondary':after,
         'primitive_quotient_functional':functional,'signed_scalar_rank_one':scalar,
         'component_formula':{'C_components':components,'D_B_overlap':overlap,'target_rank':component_rank},
         'crossing_map':{'component_order':component_names,'basis_images':crossing_basis,
                         'secondary_image':actual_crossing,'isomorphism_smith':snf_info(crossing_matrix),
                         'all_triangle_boundaries_zero':True,'nonzero_secondary_has_integral_dual':not overlap},
         'all_raw_smith_links_match':True,'actual_link_inclusions_checked':True}
    folder=ROOT/'examples'/name; folder.mkdir(parents=True,exist_ok=True)
    (folder/'model.json').write_text(json.dumps({'states':labels,'strict_order':sorted(order),'availability':profile},indent=2))
    (folder/'link_matrices.json').write_text(json.dumps(raw))
    cert={'source_cycle':enc(c),'fillings':{t:enc(z) for t,z in fills.items()},'edge_cycles':{t:enc(z) for t,z in hz.items()},
          'target_basis':[enc(reds['ay'].lifts[s]) for s in target_keys],
          'target_duals':[enc(reds['ay'].dual_cocycle(s)) for s in target_keys],
          'target_boundary_correction':enc(boundary_correction)}
    (folder/'certificate.json').write_text(json.dumps(cert,indent=2))
    (folder/'result.json').write_text(json.dumps(out,indent=2,default=int))
    print(name,'target rank',component_rank,'d1 rank',quotient['rank'],'scalar',scalar,flush=True)
    return out

def main():
    start=time.monotonic()
    result=[model('non_capped_unit'),model('nontrivial_d1_with_isolates',nd=2,nl=2,nu=2,isolates=True),
            model('rank_one_zero',bridge=True,extra=1),model('higher_rank_primitive',nd=2,nb=2,extra=2)]
    (ROOT/'low-degree-checks.json').write_text(json.dumps({'models':result,'elapsed_seconds':time.monotonic()-start},indent=2,default=int))

if __name__=='__main__': main()
