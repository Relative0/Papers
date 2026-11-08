"""Direct integral check of the refined 35-state example, independently of
the spectral-sequence/cofiber degree inference. Uses audited integer unit
cancellation; stores the full augmented simplicial boundary and residual.
"""
from pathlib import Path
import json
import runpy
import time

ROOT=Path(__file__).resolve().parent
lib=runpy.run_path(str(ROOT/'check_contractible.py'),run_name='read_only')
chains,Reduction,boundary=map(lib.get,['chains','Reduction','boundary'])

def main():
    start=time.monotonic()
    p=ROOT/'certificates/rp2'
    model=json.loads((p/'model.json').read_text())
    order=set(map(tuple,model['strict_relations']))
    missing=set(map(tuple,model['missing']))
    vertices=[(s,i) for s in model['labels'] for i in [0,1] if (s,i) not in missing]
    def lt(u,v):
        return u!=v and u[1]<=v[1] and (u[0]==v[0] or (u[0],v[0]) in order)
    ss=chains(vertices,lt)
    red=Reduction(ss)
    h=red.homology()
    assert h=={'2':{'free_rank':0,'torsion':[2]}}
    index={s:i for i,s in enumerate(ss)}
    entries=[[index[t],index[s],v] for s in ss if s for t,v in boundary({s:1}).items()]
    (p/'refined_matrix.json').write_text(json.dumps({'basis':ss,'boundary_entries':entries}))
    residual=list(red.d)
    ri={s:i for i,s in enumerate(residual)}
    data={'available_vertices':len(vertices),'augmented_simplices':len(ss),
          'reduced_integral_homology':h,'integral_unit_cancellations':len(red.steps),
          'residual_basis':residual,
          'residual_entries':[[ri[t],ri[s],v] for s in residual for t,v in red.d[s].items()],
          'elapsed_seconds':time.monotonic()-start}
    (ROOT/'refined-checks.json').write_text(json.dumps(data,indent=2))
    print(json.dumps(data,indent=2))

if __name__=='__main__': main()
