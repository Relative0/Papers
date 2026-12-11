"""Independent small certificate reader. Standard library; no replay.py import."""
import json
from collections import Counter,defaultdict
from pathlib import Path
from time import monotonic
from itertools import product

def load(name):return json.loads(Path(name).read_bytes())
def asvec(items):return {int(k):int(v) for k,v in dict(items).items()}

def verify(tag,rawfile):
    end=monotonic()+75
    raw=load(rawfile); info=load(tag+'-result.json'); packet=load(tag+'-chains.json')
    bits=raw['allowed_bits']; verts=list(product(sorted(bits),range(2)))
    covers=defaultdict(list)
    for a,b in raw['covers']:covers[a].append(b)
    def reachable(a):
        seen=set(); stack=covers[a][:]
        while stack:
            v=stack.pop()
            if v not in seen:seen.add(v);stack.extend(covers[v])
        return seen
    above={a:reachable(a) for a in bits}
    assert all(a not in above[a] for a in bits)
    exclusive=sorted([a,b] for a in bits if bits[a]==[1] for b in above[a] if bits[b]==[0])
    assert exclusive==info['exclusive_edges'] and len(exclusive)==4
    assert len({s for e in exclusive for s in e})==4
    ones={a for a in bits if bits[a]==[1]}
    zeros={a for a in bits if bits[a]==[0]}
    assert len(ones)==len(zeros)==2 and set(map(tuple,exclusive))==set(product(ones,zeros))
    xworlds={(a,b) for a in bits for b in bits[a]}
    assert xworlds==set(map(tuple,info['worlds'])) and len(xworlds)==info['world_count']
    assert len(bits)==info['states'] and sum(map(len,above.values()))==info['coarse_comparisons']
    assert sum(1 for a,b in xworlds for v,c in xworlds if (a,b)!=(v,c) and b<=c
               and (a==v or v in above[a]))==info['refined_comparisons']
    remaining=set(bits)
    for v,w,direction in info['contraction']:
        assert v!=w and v in remaining and w in remaining
        if direction=='up':
            neighborhood=remaining & above[v]
            assert w in neighborhood and neighborhood-{w}<=above[w]
        else:
            assert direction=='down'
            neighborhood={z for z in remaining if v in above[z]}
            assert w in neighborhood and all(w in above[z] for z in neighborhood-{w})
        remaining.remove(v)
    assert len(remaining)==1 and sorted(remaining)==info['retract_point']
    # Enumerate the poset simplices by prepending smaller vertices, starting at maxima of chains.
    predecessors={v:[u for u in verts if u!=v and u[1]<=v[1] and (u[0]==v[0] or v[0] in above[u[0]])] for v in verts}
    stack=[(v,) for v in verts]; refined=[()]; mixed=set()
    while stack:
        s=stack.pop()
        missing={x[1] for x in s if x[1] not in bits[x[0]]}
        if not missing:refined.append(s)
        elif len(missing)==2:mixed.add(s)
        stack.extend((u,)+s for u in predecessors[s[0]])
    basis=[tuple(map(tuple,s)) for s in packet['basis']]
    assert set(basis)==mixed and len(basis)==len(mixed)
    ids={s:i for i,s in enumerate(basis)}
    cores=[frozenset(x for x in s if x[1] not in bits[x[0]]) for s in basis]
    assert [len(x) for x in cores]==packet['filtration']
    cols={j:{ids[f]:1-2*(i%2) for i in range(len(s)) if (f:=s[:i]+s[i+1:]) in ids} for j,s in enumerate(basis)}
    assert list(cols.values())==[asvec(col) for col in packet['boundary_columns']]
    m=info.get('multiplier')
    if m is not None:
        src=asvec(info['source_chain']); tgt=asvec(info['target_chain'])
        def bd(c):
            out=Counter()
            for a,v in c.items():
                for b,q in cols[a].items():out[b]+=q*v
            return {b:q for b,q in out.items() if q}
        assert bd(src)=={i:m*v for i,v in tgt.items()} and bd(tgt)=={}
        assert max(len(cores[i]) for i in src)==4 and max(len(cores[i]) for i in tgt)==2
    # Verify every recorded elementary unit over Z using column operations.
    # No search for pivots and no reliance on the first reducer's row incidence lists.
    for x,t,value in packet['pivots']:
        assert monotonic()<end
        pivot=cols.pop(x); assert abs(value)==1 and pivot[t]==value and cores[x]==cores[t]
        del cols[t]
        for col in cols.values():
            col.pop(x,None)
            if t not in col:continue
            z=col[t]//value
            for k,a in pivot.items():
                new=col.get(k,0)-z*a
                if new:col[k]=new
                else:col.pop(k,None)
    assert cols=={r['basis_id']:asvec(r['boundary']) for r in info['remaining']}
    for rec in info['remaining']:
        i=rec['basis_id'];assert rec['degree']==len(basis[i])-1 and rec['filtration']==len(cores[i])
    if m is not None:
        assert abs(m)==2 and len(cols)==2 and cols[info['source']]=={info['target']:m}
    else:
        assert len(cols)==3
        source=next(i for i in cols if len(cores[i])==4)
        target,coeff=next(iter(cols[source].items()))
        assert len(cols[source])==1 and len(cores[target])==3 and abs(coeff)==1
    # Independent F2 elimination on the full augmented refined complex.
    index={s:i for i,s in enumerate(refined)}
    dimensions=Counter(len(s)-1 for s in refined); pivots=defaultdict(dict)
    for s in refined:
        n=len(s)-1; column=sum(1<<index[s[:k]+s[k+1:]] for k in range(len(s)))
        while column:
            high=column.bit_length()-1
            if high not in pivots[n]:pivots[n][high]=column;break
            column^=pivots[n][high]
    betti={d:b for d,size in dimensions.items() if (b:=size-len(pivots[d])-len(pivots[d+1]))}
    assert betti==({2:1,3:1} if m else {2:1})
    return {'tag':tag,'direct_chain_equation':m is not None,'signed_multiplier':m,'refined_reduced_F2_betti':betti,
            'verified_beat_points':len(info['contraction']),'verified_worlds':len(xworlds),
            'basis_cells':len(basis),'certified_pivots':len(packet['pivots']),'residual':info['remaining']}

if __name__=='__main__':
    tags=[('primary','raw29.json'),('tampered29','tampered29.json'),
          ('trial28-plain','trial28-plain-raw.json'),('trial28-transfer','trial28-transfer-raw.json'),
          ('comparison30','comparison30-raw.json'),('comparison35','comparison35-raw.json')]
    out=[verify(tag,path) for tag,path in tags]
    Path('certificate-audit.json').write_bytes((json.dumps(out,indent=2)+'\n').encode('utf8'))
    print([(r['tag'],r['signed_multiplier'],r['basis_cells']) for r in out])

