"""Independent replay and raw Smith checks; does not import the generator."""
from collections import defaultdict
from pathlib import Path
import json
import time
from sympy import Matrix, ZZ
from sympy.matrices.normalforms import smith_normal_form

ROOT=Path(__file__).resolve().parent


def key(x):
    return tuple(map(tuple,x))


def plus(a,b,c=1):
    for s,v in b.items():
        a[s]=a.get(s,0)+c*v
        if not a[s]: del a[s]
    return a


def chain(entries):
    return {key(e['simplex']):e['coefficient'] for e in entries}


def bd(z):
    ans={}
    for s,v in z.items():
        for i in range(len(s)):
            plus(ans,{s[:i]+s[i+1:]:v*(-1)**i})
    return ans


def raw_smith(basis,degrees,entries):
    bydim=defaultdict(list)
    for i,q in enumerate(degrees): bydim[q].append(i)
    entries_by_degree=defaultdict(list)
    for t,s,v in entries:
        assert degrees[s]==degrees[t]+1
        entries_by_degree[degrees[s]].append((t,s,v))
    ranks={}
    torsion=defaultdict(list)
    shapes={}
    for q in sorted(bydim):
        ss=bydim[q]
        tt=bydim[q-1]
        shapes[q]=[len(tt),len(ss)]
        if not tt or not ss:
            ranks[q]=0
            continue
        si={s:i for i,s in enumerate(ss)}
        ti={t:i for i,t in enumerate(tt)}
        mat=Matrix.zeros(len(tt),len(ss))
        for t,s,v in entries_by_degree[q]: mat[ti[t],si[s]]=v
        sm=smith_normal_form(mat,domain=ZZ)
        nonzero=[abs(int(sm[i,i])) for i in range(min(sm.shape)) if sm[i,i]]
        ranks[q]=len(nonzero)
        torsion[q-1]=[v for v in nonzero if v>1]
    answer={}
    for q,ss in sorted(bydim.items()):
        rank=len(ss)-ranks.get(q,0)-ranks.get(q+1,0)
        if rank or torsion[q]: answer[str(q)]={'free_rank':rank,'torsion':torsion[q]}
    return {'homology':answer,'raw_matrix_shapes':shapes,'boundary_ranks':ranks}


def replay(name):
    folder=ROOT/'certificates'/name
    model=json.loads((folder/'model.json').read_text())
    matrices=json.loads((folder/'link_matrices.json').read_text())
    cert=json.loads((folder/'zigzag.json').read_text())
    bases={tag:set(map(key,data['basis'])) for tag,data in matrices.items()}
    # Rebuild the permitted poset independently from the facet sets.
    labels=model['labels']
    faces={s:frozenset(map(int,s[1:].split('_'))) for s in labels if s.startswith('f')}
    order=set()
    for s in labels:
        for t in labels:
            if s==t: continue
            if (s in ['a','ap'] and t not in ['a','ap'] or
                t in ['y','yp'] and s not in ['y','yp'] or
                s in faces and t in faces and faces[s]<faces[t]): order.add((s,t))
    assert order==set(map(tuple,model['strict_relations']))
    missing=list(map(tuple,model['missing']))
    available=[(s,i) for s in labels for i in [0,1] if (s,i) not in missing]
    def lt(v,w): return v!=w and (v[0]==w[0] or (v[0],w[0]) in order) and v[1]<=w[1]
    missing_by_tag=dict(zip('abxy',missing))
    for tag,expected_basis in bases.items():
        core=[missing_by_tag[c] for c in tag]
        vs=[v for v in available if all(lt(v,w) or lt(w,v) for w in core)]
        regenerated={()}
        todo=[()]
        while todo:
            s=todo.pop()
            for v in vs:
                if not s or lt(s[-1],v):
                    new=s+(v,)
                    regenerated.add(new)
                    todo.append(new)
        assert regenerated==expected_basis, ('allowed-link geometry', name, tag)
        data=matrices[tag]
        indices={key(s):i for i,s in enumerate(data['basis'])}
        expected_entries={(indices[t],indices[s],v) for s in regenerated if s for t,v in bd({s:1}).items()}
        assert expected_entries==set(map(tuple,data['boundary_entries']))
    c=chain(cert['source_cycle'])
    assert not bd(c)
    triples=['abx','aby','axy','bxy']
    signs=[-1,1,-1,1]
    fills={tag:chain(z) for tag,z in cert['triple_fillings'].items()}
    for tag,sign in zip(triples,signs):
        assert set(fills[tag])<=bases[tag]
        assert bd(fills[tag])=={s:sign*v for s,v in c.items()}
    hspec={'abx':{'bx':1,'ax':-1},'aby':{'by':1,'ay':-1},
           'axy':{'ax':1,'ay':-1},'bxy':{'bx':1,'by':-1}}
    expected={e:{} for e in ['ax','ay','bx','by']}
    for t,fill in fills.items():
        for e,sign in hspec[t].items(): plus(expected[e],fill,sign)
    for e,z in expected.items():
        assert set(z)<=bases[e]
        assert z==chain(cert['edge_cycles'][e])
        assert not bd(z)
        generators=[chain(g) for g in cert['edge_reduced_bases'][e]]
        duals=[chain(g) for g in cert['edge_dual_cocycles'][e]]
        coords=[]
        for g,phi in zip(generators,duals):
            assert not bd(g)
            assert sum(v*phi.get(s,0) for s,v in g.items())==1
            for simplex in bases[e]:
                if len(simplex)==4:
                    assert sum(v*phi.get(s,0) for s,v in bd({simplex:1}).items())==0
            coords.append(sum(v*phi.get(s,0) for s,v in z.items()))
        rebuilt=bd(chain(cert['edge_boundary_corrections'][e]))
        for g,value in zip(generators,coords): plus(rebuilt,g,value)
        assert rebuilt==z
        published=json.loads((folder/'result.json').read_text())['d2_coordinates'][e]
        assert coords==published
    return {'poset_and_nine_links_regenerated':True,'raw_boundaries_rebuilt':True,
            'source_cycle_closed':True,'four_integer_filling_identities':True,
            'signed_core_deletion_identities':True,'four_edge_cycles_closed':True,
            'primitive_target_dual_and_signed_d2_verified':True}


def main():
    start=time.monotonic()
    summary=json.loads((ROOT/'checks.json').read_text())
    result={'replay':{m['name']:replay(m['name']) for m in summary['models']}}
    folder=ROOT/'certificates'/'rp2'
    links=json.loads((folder/'link_matrices.json').read_text())
    result['rp2_raw_smith_links']={}
    for tag,data in links.items():
        print('Raw Smith',tag,flush=True)
        check=raw_smith(data['basis'],[len(s)-1 for s in data['basis']],data['boundary_entries'])
        assert check['homology']==summary['models'][0]['links'][tag]['homology']
        result['rp2_raw_smith_links'][tag]=check
    rel=json.loads((folder/'relative_matrix.json').read_text())
    print('Raw Smith full relative complex',flush=True)
    result['rp2_raw_smith_relative']=raw_smith(rel['basis'],rel['degrees'],rel['boundary_entries'])
    assert result['rp2_raw_smith_relative']['homology']=={'4':{'free_rank':0,'torsion':[2]}}
    result['elapsed_seconds']=time.monotonic()-start
    (ROOT/'independent-checks.json').write_text(json.dumps(result,indent=2))
    print('Independent certificate replay and raw Smith checks passed',result['elapsed_seconds'],flush=True)


if __name__=='__main__': main()
