"""Second filtered reduction from Hasse covers only. No discovery code or pivot log."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import time


def reduce_raw(raw):
    stop = time.monotonic()+90
    bits = raw['allowed_bits']
    above = {u:set() for u in bits}
    for u,v in raw['covers']:
        above[u].add(v)
    while True:
        expanded = {u:vs.union(*(above[v] for v in vs)) for u,vs in above.items()}
        if expanded == above:
            break
        above = expanded
    assert all(u not in vs for u,vs in above.items())
    vertices = sorted(product(bits,(0,1)), reverse=True)
    predecessors = {v:[u for u in vertices if u != v and u[1] <= v[1]
                       and (u[0]==v[0] or v[0] in above[u[0]])] for v in vertices}
    pending = [(v,) for v in vertices]
    cells = []
    cores = []
    while pending:
        simplex = pending.pop()
        forbidden = tuple(v for v in simplex if v[1] not in bits[v[0]])
        if {v[1] for v in forbidden} == {0,1}:
            cells.append(simplex)
            cores.append(forbidden)
        pending.extend((u,)+simplex for u in predecessors[simplex[0]])
    index = {s:i for i,s in enumerate(cells)}
    columns = {}
    for j,s in enumerate(cells):
        face_ids = [(k,index[f]) for k in range(len(s)) if (f:=s[:k]+s[k+1:]) in index]
        columns[j] = {i:(-1)**k for k,i in face_ids}
    # Reduce highest filtration first, then highest simplex degree, then reverse simplex order.
    # Scan columns directly for clearing. Every accepted pivot uses the same forbidden core.
    order = sorted(columns, key=lambda j:(len(cores[j]), len(cells[j]), cells[j]), reverse=True)
    powers = Counter()
    transcript_hash = sha256()
    while True:
        assert time.monotonic() < stop, 'Independent elimination exceeded its single-case budget'
        pick = None
        for j in order:
            if j not in columns:
                continue
            eligible = [i for i,x in columns[j].items() if abs(x)==1 and cores[i]==cores[j]]
            if eligible:
                pick = (j,max(eligible,key=lambda i:cells[i]))
                break
        if pick is None:
            break
        j,i = pick
        pivot = columns.pop(j)
        sign = pivot[i]
        del columns[i]
        powers[len(cores[i])] += 1
        transcript_hash.update(f'{j} {i} {sign}\n'.encode('ascii'))
        for col in columns.values():
            col.pop(j,None)
            coeff = col.get(i,0) * sign
            if coeff:
                for k,val in pivot.items():
                    m = col.get(k,0) - coeff*val
                    if m:
                        col[k] = m
                    else:
                        col.pop(k,None)
    residual = []
    for j,col in columns.items():
        residual.append({'local_id':j, 'degree':len(cells[j])-1,'filtration':len(cores[j]),
                         'simplex':cells[j],'boundary':sorted(col.items())})
    sources = [(j,col) for j,col in columns.items() if col]
    assert len(sources)==1
    j,col = sources[0]
    assert len(col)==1
    i,m = next(iter(col.items()))
    assert (len(cells[j])-1,len(cores[j]),len(cells[i])-1)==(5,4,4)
    shape = sorted((len(cells[k])-1,len(cores[k])) for k in columns)
    return {'mixed_cells':len(cells),'pivots_by_filtration':powers,
            'pivot_order_sha256':transcript_hash.hexdigest(),'residual':residual,'shape':shape,
            'signed_coefficient':m,'filtration_drop':len(cores[j])-len(cores[i])}


def main():
    import audit_certificate
    root = Path(__file__).resolve().parent
    import os
    os.chdir(root)
    # The parent runner caps the Windows process tree at one CPU. Also works standalone.
    tags = ['28-plain','28-02','28-04','28-24','27-045-to-45']
    receipt = []
    for tag in tags:
        rawname = tag+'-raw.json'
        # The new calculation does not read any result, simplex or boundary transcript.
        alt = reduce_raw(json.loads(Path(rawname).read_bytes()))
        audited = audit_certificate.verify(tag,rawname)
        q = abs(alt['signed_coefficient'])
        if tag=='28-plain':
            assert (alt['filtration_drop'],q)==(1,1) and audited['signed_multiplier'] is None
            assert alt['shape']==[(4,2),(4,3),(5,4)]
        else:
            assert alt['shape']==[(4,2),(5,4)]
            assert alt['filtration_drop']==2 and q==abs(audited['signed_multiplier'])==2
        assert alt['mixed_cells']==audited['basis_cells']
        receipt.append({'case':tag,'independent_reduction':alt,'certificate_check':audited})
        print(tag,'independent signed coefficient',alt['signed_coefficient'],'drop',alt['filtration_drop'],
              'worlds',audited['verified_worlds'],flush=True)
    Path('independent.json').write_bytes((json.dumps(receipt,indent=2,sort_keys=True)+'\n').encode())


if __name__=='__main__':
    main()
