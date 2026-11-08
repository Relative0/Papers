"""Independent raw Smith check of the newly added direct refined complex."""
from pathlib import Path
import json
import runpy
import time

HERE = Path(__file__).resolve().parent
lib = runpy.run_path(str(HERE/'audit_contractible.py'),run_name='library_only')


def main():
    start = time.monotonic()
    directory = HERE.parent/'certificates'/'rp2'
    model = json.loads((directory/'model.json').read_text())
    stored = json.loads((directory/'refined_matrix.json').read_text())
    # audit_contractible.py independently validates these order relations
    # against the generating definition. Here enumerate the refined complex.
    order = set(map(tuple,model['strict_relations']))
    missing = set(map(tuple,model['missing']))
    vertices = [(s,i) for s in model['labels'] for i in [0,1] if (s,i) not in missing]
    less = lambda u,v:u!=v and u[1]<=v[1] and (u[0]==v[0] or (u[0],v[0]) in order)
    expected = lib['all_chains'](vertices,less)
    ss = list(map(lib['key'],stored['basis']))
    assert expected == set(ss) and len(expected)==len(ss)
    differential = lib['chain_differential'](ss)
    assert {(i,j,v) for j,d in differential.items() for i,v in d.items()} == set(map(tuple,stored['boundary_entries']))
    for d in differential.values():
        dd = {}
        for i,v in d.items():
            lib['add'](dd,differential[i],v)
        assert not dd
    raw = lib['raw_homology'](ss,[len(s)-1 for s in ss],differential)
    assert raw['homology'] == {2:{'free_rank':0,'torsion':[2]}}
    result = {'actual_refined_poset_chain_matrix_verified':True,
              'boundary_squared_zero':True,'raw_smith':raw,
              'elapsed_seconds':time.monotonic()-start}
    (HERE/'refined-audit-results.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
