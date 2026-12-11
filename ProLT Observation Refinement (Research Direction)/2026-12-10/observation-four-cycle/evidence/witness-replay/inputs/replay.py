"""Standalone exact finite-poset replay. Standard Python only, from covers and bits."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parent
FROZEN = '328ca953984cf04a91f2325f3000ac65ce44c9f72d5e75b60ad46289ad7b35db'


def write(name, data):
    (ROOT / name).write_bytes((json.dumps(data, sort_keys=True, separators=(',', ':'))+'\n').encode())


def one_cpu():
    if sys.platform == 'win32':
        import ctypes as c
        k=c.WinDLL('kernel32', use_last_error=True)
        mask=c.c_size_t(); system=c.c_size_t(); h=c.c_void_p(-1)
        assert k.GetProcessAffinityMask(h,c.byref(mask),c.byref(system))
        assert k.SetProcessAffinityMask(h,c.c_size_t(mask.value & -mask.value))
        assert k.GetProcessAffinityMask(h,c.byref(mask),c.byref(system)) and mask.value.bit_count()==1


def close(vertices, edges):
    order=set(edges)
    for via in vertices:
        before=[v for v in vertices if (v,via) in order]
        after=[v for v in vertices if (via,v) in order]
        order.update(product(before,after))
    assert all(v!=w for v,w in order)
    return order


def covers(vertices, order):
    return sorted((v,w) for v,w in order if not any((v,u) in order and (u,w) in order for u in vertices))


def contraction(vertices, order):
    remaining=set(vertices); steps=[]
    while len(remaining)>1:
        for v in sorted(remaining):
            for up in (True, False):
                neighbors=sorted(w for w in remaining if ((v,w) if up else (w,v)) in order)
                w=next((u for u in neighbors if all(z==u or ((u,z) if up else (z,u)) in order for z in neighbors)),None)
                if w is not None: break
            if w is not None: break
        else: raise ValueError('coarse contraction not certified by beat points')
        steps.append([v,w,'up' if up else 'down']); remaining.remove(v)
    return steps,sorted(remaining)


def add(vector, key, coeff):
    q=vector.get(key,0)+coeff
    if q: vector[key]=q
    else: vector.pop(key,None)


def scaled_add(total, other, scale):
    for i,v in other.items(): add(total,i,scale*v)


def boundary(cols, chain):
    result={}
    for j,q in chain.items(): scaled_add(result,cols[j],q)
    return result


def chain_basis(vertices, successors):
    # The tuple records the strict increasing order, giving the simplex orientation.
    stack=[()]; out=[]
    while stack:
        s=stack.pop(); out.append(s)
        stack.extend(s+(v,) for v in reversed(vertices if not s else successors[s[-1]]))
    return sorted(out,key=lambda s:(len(s),s))


def columns(cells):
    index={s:i for i,s in enumerate(cells)}
    mat=[]
    for s in cells:
        col={}
        for k in range(len(s)):
            face=s[:k]+s[k+1:]
            if face in index: col[index[face]]=(-1)**k
        mat.append(col)
    assert all(not boundary(mat,c) for c in mat)
    return mat


def sparse_reduce(cells, original, filtration, stop):
    # Eliminate an oriented unit x -> t using integral basis changes.
    # Requiring equal filtration of x,t makes the contraction filtered.
    d={i:dict(col) for i,col in enumerate(original)}
    incoming={i:set() for i in d}
    for j,col in d.items():
        for i in col: incoming[i].add(j)
    steps=[]
    while True:
        if monotonic()>stop: raise TimeoutError('reduction exceeded time budget')
        candidate=None
        for j,col in d.items():
            t=next((i for i,a in col.items() if abs(a)==1 and filtration[i]==filtration[j]),None)
            if t is not None:
                candidate=(j,t); break
        if candidate is None: break
        j,t=candidate; pivot=d[j][t]
        updates=[]
        for k in sorted(incoming[t]-{j}):
            factor=d[k][t]*pivot
            updates.append([k,factor])
            for i,a in d[j].items():
                before=i in d[k]
                add(d[k],i,-factor*a)
                if i not in d[k]: incoming[i].discard(k)
                elif not before: incoming[i].add(k)
        # Quotient by the pair; columns and higher-degree cofaces are adjusted.
        for k in list(incoming[j]): del d[k][j]
        for i in d[j]: incoming[i].discard(j)
        for i in d[t]: incoming[i].discard(t)
        del d[j],d[t],incoming[j],incoming[t]
        steps.append((j,t,pivot,updates))
    assert all(not boundary(d,col) for col in d.values())
    return d,steps


def lift(survivor, steps):
    # Reverse inclusions of the remaining basis: k lifts to k - factor*j.
    chain={survivor:1}
    for j,t,pivot,updates in reversed(steps):
        add(chain,j,-sum(factor*chain.get(k,0) for k,factor in updates))
    return chain


def prepare(raw):
    bits=raw['allowed_bits']; labels=sorted(bits)
    assert all(b in ([0],[1],[0,1]) for b in bits.values())
    generators=list(map(tuple,raw['covers']))
    assert all(v in bits and w in bits for v,w in generators)
    order=close(labels,generators)
    assert sorted(generators)==covers(labels,order)
    up=[v for v in labels if bits[v]==[1]]; down=[v for v in labels if bits[v]==[0]]
    exclusive=sorted((v,w) for v,w in product(up,down) if (v,w) in order)
    if len(up)!=2 or len(down)!=2 or len(exclusive)!=4: raise ValueError('exclusive inversion graph differs from one K2,2')
    worlds=[(v,b) for v in labels for b in bits[v]]
    # Recreate the Boolean signatures using one old test per principal downset coordinate.
    old={v:tuple(int(q==v or (q,v) in order) for q in labels) for v in labels}
    assert len(set(old.values()))==len(labels)
    sig={(v,b):old[v]+(b,) for v,b in worlds}
    refined={(u,v) for u in worlds for v in worlds if u!=v and all(x<=y for x,y in zip(sig[u],sig[v]))}
    product_vertices=list(product(labels,(0,1)))
    product_order={(u,v) for u in product_vertices for v in product_vertices if
                   u!=v and u[1]<=v[1] and (u[0]==v[0] or (u[0],v[0]) in order)}
    assert refined=={(u,v) for u,v in product_order if u in sig and v in sig}
    return labels,order,exclusive,worlds,product_vertices,product_order,refined


def replay(raw, save=None):
    stop=monotonic()+100
    labels,order,exclusive,worlds,full,prod,ref=prepare(raw)
    steps,point=contraction(labels,order)
    available=set(worlds)
    succ={v:[w for w in full if (v,w) in prod] for v in full}
    mixed=[]; degree=[]; refined=[]
    for s in chain_basis(full,succ):
        missing=[v for v in s if v not in available]
        if not missing: refined.append(s)
        elif {v[1] for v in missing}=={0,1}:
            mixed.append(s);degree.append(len(missing))
    mat=columns(mixed)
    d,ops=sparse_reduce(mixed,mat,degree,stop)
    info={'states':len(labels),'world_count':len(worlds),'worlds':worlds,'refined_comparisons':len(ref),
          'coarse_comparisons':len(order),'exclusive_edges':exclusive,'contraction':steps,
          'retract_point':point,'mixed_dimensions':dict(Counter(len(s)-1 for s in mixed)),
          'filtered_unit_cancellations':len(ops),
          'remaining':[{'basis_id':j,'degree':len(mixed[j])-1,'filtration':degree[j],
                        'boundary':col} for j,col in d.items()]}
    # This specific two-generator test makes no classification when the residual is larger.
    srcs=[j for j in d if (degree[j],len(mixed[j])-1)==(4,5)]
    tgts=[j for j in d if (degree[j],len(mixed[j])-1)==(2,4)]
    if len(d)==2 and len(srcs)==len(tgts)==1 and set(d[srcs[0]])=={tgts[0]}:
        x,y=srcs[0],tgts[0]; m=d[x][y]
        X,Y=lift(x,ops),lift(y,ops)
        assert not boundary(mat,Y)
        assert boundary(mat,X)=={j:m*c for j,c in Y.items()}
        assert all(degree[j]<=4 for j in X) and all(degree[j]<=2 for j in Y)
        info.update(multiplier=m,source=x,target=y,source_chain=sorted(X.items()),target_chain=sorted(Y.items()))
    # Unfiltered, independent raw reduction of the augmented refined order complex.
    rf=columns(refined); rd,ro=sparse_reduce(refined,rf,[0]*len(refined),stop)
    info['refined_dimensions']=dict(Counter(len(s)-1 for s in refined))
    info['refined_remaining']=[{'basis_id':j,'degree':len(refined[j])-1,'boundary':col} for j,col in rd.items()]
    if abs(info.get('multiplier',0))==2:
        assert len(rd)==2
        a,b=sorted(rd,key=lambda j:len(refined[j]))
        assert len(refined[a])==3 and len(refined[b])==4 and not rd[a] and set(rd[b])=={a} and abs(rd[b][a])==2
    if save:
        write(save+'-chains.json',{'basis':mixed,'boundary_columns':mat,'filtration':degree,
                                   'pivots':[(j,t,a) for j,t,a,_ in ops]})
        write(save+'-result.json',info)
    return info


def frozen():
    path=ROOT/'raw29.json'
    assert sha256(path.read_bytes()).hexdigest()==FROZEN
    return json.loads(path.read_bytes())


if __name__=='__main__':
    one_cpu()
    r=replay(frozen(),'primary')
    m=r.get('multiplier')
    print({k:r[k] for k in ('states','world_count','mixed_dimensions','filtered_unit_cancellations','remaining','refined_remaining')})
    assert abs(m or 0)==2,'magnitude-two filtered residual not certified'
    print('Signed multiplier in fresh pivot bases:',m)

