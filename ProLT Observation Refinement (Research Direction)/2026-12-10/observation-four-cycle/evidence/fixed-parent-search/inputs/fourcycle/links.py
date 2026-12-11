"""Reconstruct and reduce each available mixed-core link directly."""
import itertools
import json
from collections import Counter
from pathlib import Path
from time import monotonic

import replay

def run(tag,raw):
    labels,q,exclusive,worlds,full,p,refined=replay.prepare(raw)
    absent=set(full)-set(worlds)
    assert absent=={('a',0),('f0',0),('f0_1_2',1),('y',1)}
    ordered=[('a',0),('f0',0),('f0_1_2',1),('y',1)]
    assert all((x,y) in p for x,y in itertools.combinations(ordered,2))
    receipt=[]
    for size in range(2,5):
        for core in itertools.combinations(ordered,size):
            if len({v[1] for v in core})!=2:continue
            # A chain of available vertices extends the fixed core exactly when every member
            # is comparable to every core vertex in the product order.
            vertices=[v for v in worlds if all((c,v) in p or (v,c) in p for c in core)]
            succ={v:[w for w in vertices if (v,w) in p] for v in vertices}
            basis=replay.chain_basis(vertices,succ)
            cols=replay.columns(basis)
            residual,ops=replay.sparse_reduce(basis,cols,[0]*len(basis),monotonic()+90)
            assert all(not c for c in residual.values()),'unexpected residual boundary in link'
            reduced=sorted(len(basis[j])-1 for j in residual)
            expect=[1] if len(core)==4 else ([2] if core==(ordered[0],ordered[-1]) else [])
            assert reduced==expect
            receipt.append({'core':core,'available_vertices':len(vertices),'augmented_cells':len(basis),
                'unit_pivots':len(ops),'free_reduced_Z_degrees':reduced})
    assert len(receipt)==9
    return receipt
