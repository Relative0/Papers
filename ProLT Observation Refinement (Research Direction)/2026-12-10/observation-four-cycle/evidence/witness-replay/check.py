"""Integral control, quotient map checks and 16-state one-point extensions."""
from itertools import product,combinations
from pathlib import Path
from collections import Counter
from time import monotonic
import os,json,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'inputs'))
import replay,audit_certificate
W=D/'inputs/witness'
raw=json.loads((W/'best-raw.json').read_text())
vs,order,exclusive,available,full,rel,ref=replay.prepare(raw)
a,b,x,y='a','f0','f0_1_2','y'
interval=sorted(v for v in vs if (a,v) in order and (v,y) in order)
assert len(interval)==13
core=[(a,0),(b,0),(x,1),(y,1)]
deadline=monotonic()+180
def homology(vertices,lt):
    cells=replay.chain_basis(sorted(vertices),{v:sorted(w for w in vertices if (v,w) in lt) for v in vertices})
    boundary=replay.columns(cells)
    residual,ops=replay.sparse_reduce(cells,boundary,[0]*len(cells),deadline)
    rows={j:dict(degree=len(cells[j])-1,boundary=d) for j,d in residual.items()}
    used=set();groups={}
    for j,d in residual.items():
        if not d:continue
        assert len(d)==1
        i,n=next(iter(d.items()))
        assert i not in used and j not in used and not residual[i]
        used.update((i,j))
        groups.setdefault(len(cells[i])-1,[]).append(abs(n))
    for j in set(rows)-used:groups.setdefault(rows[j]['degree'],[]).append(0)
    return groups,len(cells)
Rhom,_=homology(interval,order)
assert Rhom=={1:[2]}
os.chdir(W)
upper=audit_certificate.verify('best','best-raw.json')
assert upper['verified_worlds']==30 and abs(upper['signed_multiplier'])==2
mixed=json.loads((W/'best-chains.json').read_text())
simplices=[tuple(map(tuple,s)) for s in mixed['basis']]
columns=replay.columns(simplices)
edges={}
for u,v in product(core[:2],core[2:]):
    verts=[w for w in full if all((w,z) in rel or (z,w) in rel for z in (u,v))]
    profile,n=homology(verts,rel)
    assert profile==({2:[2]} if (u,v)==(core[0],core[3]) else {3:[0]})
    def project(s):
        if u not in s or v not in s:return None
        exponent=s.index(u)+s.index(v)-1
        return tuple(w for w in s if w not in (u,v)),(-1)**exponent
    images=[project(s) for s in simplices]
    nonzero=[p[0] for p in images if p is not None]
    assert len(set(nonzero))==len(nonzero)==n
    for j,col in enumerate(columns):
        lhs=Counter()
        for i,val in col.items():
            if images[i] is not None:
                face,sgn=images[i];lhs[face]+=val*sgn
        rhs={}
        if images[j] is not None:
            face,sgn=images[j]
            rhs={face[:i]+face[i+1:]:sgn*(-1)**i for i in range(len(face))}
        assert {k:v for k,v in lhs.items() if v}==rhs
    edges[u[0]+' / '+v[0]]=dict(reduced_groups=profile,link_cells=n,columns_checked=len(columns))
# On the fixed 15-state interval with caps, enumerate every way to add one state:
# a down-set of strict predecessors and an up-set of strict successors.
back=[a,*interval,y];ids={v:1<<i for i,v in enumerate(back)}
pred={v:sum(ids[w] for w in back if (w,v) in order) for v in back}
succ={v:sum(ids[w] for w in back if (v,w) in order) for v in back}
def ideals(neighbors):
    result=[]
    for m in range(1<<len(back)):
        if all(m&k==0 or neighbors[v]&~m==0 for v,k in ids.items()):result.append(m)
    return result
downs,ups=ideals(pred),ideals(succ);counts=Counter()
for low in downs:
    permitted=(1<<len(back))-1
    for v,k in ids.items():
        if low&k:permitted &=succ[v]
    for high in ups:
        if high&~permitted:continue
        # If both endpoints surround the new state it belongs to the new interval.
        interior=bool(low&ids[a] and high&ids[y])
        supplies_lower=bool(high&ids[b] and not low&ids[a])
        supplies_upper=bool(low&ids[x] and not high&ids[y])
        assert not (supplies_lower and supplies_upper)
        key='inside interval' if interior else 'only lower' if supplies_lower else 'only upper' if supplies_upper else 'neither'
        counts[key]+=1
# Removing one actual auxiliary anchor gives a positive control for each missing-side obstruction.
controls={}
for removed,zero_edge in [('ap',(core[1],core[3])),('yp',(core[0],core[2]))]:
    w=[p for p in full if p[0]!=removed and all((p,z) in rel or (z,p) in rel for z in zero_edge)]
    assert homology(w,rel)[0]=={}
    controls[removed]='required degree-three class absent'
lower=[v for v in vs if (v,b) in order and v!=a and (a,v) not in order]
higher=[v for v in vs if (x,v) in order and v!=y and (v,y) not in order]
assert lower==['ap'] and higher==['yp']
out=dict(interval=interval,interval_reduced_integer_groups=Rhom,lower=lower,upper=higher,
         full_links=edges,upper_certificate=upper,one_point_extensions=counts,controls=controls)
(D/'verification.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print('PASS',counts,edges)
