"""Finite authorized local checks/build; no external service or settings changes."""
from pathlib import Path
import subprocess,sys,json
R=Path(__file__).resolve().parents[1]
jobs=[('seal hostile source/art review',[sys.executable,'-B',str(R/'reviews/hostile-integration-r1/seal_review.py')]),('copy closed mathematical evidence',[sys.executable,'-B',str(R/'code/assemble_round2.py')]),('reproduce new exact certificates',[sys.executable,'-B',str(R/'code/reproduce_round2.py'),'--out',str(R/'verification/isolated-round2')]),('build current PDF',[sys.executable,'-B',str(R/'code/build.py')])]
log=R/'verification/closure-jobs.json';assert not log.exists()
records=[]
for name,argv in jobs:
    print('START',name,flush=True)
    r=subprocess.run(argv,cwd=R,capture_output=True,text=True,encoding='utf-8',errors='replace')
    records.append(dict(name=name,argv=argv,exit_code=r.returncode,stdout=r.stdout,stderr=r.stderr))
    log.write_text(json.dumps(dict(status='running' if r.returncode==0 else 'FAIL',runs=records,execution='Scoped approved per-command technical exception after managed runner sandbox-helper provisioning failed; no permission/settings/helper changes.'),indent=2)+'\n')
    print(r.stdout[-2000:],flush=True)
    if r.stderr:print(r.stderr[-1500:],flush=True)
    r.check_returncode()
log.write_text(json.dumps(dict(status='PASS',runs=records,execution='Parent executed approved scoped local checks/build under technical exception; no global permissions changed.'),indent=2)+'\n')
print('PASS all finite closure/build jobs',flush=True)
