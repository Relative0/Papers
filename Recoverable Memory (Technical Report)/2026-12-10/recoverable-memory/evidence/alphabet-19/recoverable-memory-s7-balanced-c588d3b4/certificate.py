"""Check all three saved orientations with the two tight projection parity constraints."""
from pathlib import Path
from itertools import product
from hashlib import sha256
import json

D=Path(__file__).resolve().parent
FIFTH=D.parent/'recoverable-memory-s7-coupled-82a526b8'
INPUT=D.parent/'recoverable-memory-s7-slices-d5f52074'/'profiles.json'

def verify_fifth():
    assert sha256((FIFTH/'replay.json').read_bytes()).hexdigest()=='36ec212cd1ea117d9cc9336ee3c36ebd1af16e6f3495f40b18c45f690deee80a'
    evidence=json.loads((FIFTH/'replay.json').read_bytes())
    assert len(evidence['orientations'])==6
    assert all(o['accepted']==0 and o['examined']==204120 for o in evidence['orientations'])

def main():
    verify_fifth()
    raw=INPUT.read_bytes()
    assert sha256(raw).hexdigest()=='6d047cf1c5a09ca828db763595ece819ccd0a6db7727537866fb901b6ceaa6f2'
    prior=json.loads(raw)
    solutions=[]
    for record in prior['vectors']:
        if not record['passes_slice'] or record['shape']!=[0,0,0,19]: continue
        n=[0]*3
        for t,k in zip(prior['types'],record['counts']):
            if k:
                assert sorted(t)==[2,2,3]
                n[t.index(3)]=k
        i=n.index(7); j,k=[z for z in range(3) if z!=i]
        assert n[j]==n[k]==6
        # Each tight projection has six incidence-or-oddness units per cell.
        assert 19*12+4*6==42*6
        options=[(a,b,c) for a,b,c in product(range(8),range(7),range(7))
                 if 4*a+8*b+6*c==36 and 4*a+6*b+8*c==36]
        assert options==[(2,2,2)]
        supplied=7*options[0][0]
        required=3*n[i]
        assert supplied!=required
        solutions.append(dict(long_fiber_counts=n,origin_order=[i,j,k],
                              local_options=options,forced_total=supplied,required_total=required))
    assert len(solutions)==3 and len({s['origin_order'][0] for s in solutions})==3
    (D/'certificate.json').write_text(json.dumps(solutions,indent=2)+'\n')
    print('Excluded:',[s['long_fiber_counts'] for s in solutions],'; each forces 14 but requires 21.')

if __name__=='__main__': main()

