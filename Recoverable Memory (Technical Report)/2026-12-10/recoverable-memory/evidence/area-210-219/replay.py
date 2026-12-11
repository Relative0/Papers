"""Recheck the lower-incidence certificates in a disposable copy, one slice per invocation."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
sign = 'handoff/review-work/recoverable-memory-s7-sign-d5441e7a'
area = 'handoff/review-work/recoverable-memory-s7-area216-1af3c9bd'
c21 = 'handoff/review-work/recoverable-memory-s7-c360b3cc'
r17 = 'run-2026-11-26'
r18 = 'continuation-2026-11-26'
balanced = 'round-next-2026-11-26'
nine = 'memory219-2026-11-27'
five = 'memory219-pair-star-2026-11-27'

def run(work, folder, script, outputs, args=(), seconds=800):
    for f in outputs:
        # No acceptance of stale output.
        (work/folder/f).unlink(missing_ok=True)
    cmd = [sys.executable, '-B', script, *args]
    proc = subprocess.run(cmd, cwd=work/folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          timeout=seconds, text=True)
    if proc.returncode:
        raise RuntimeError(f'{folder}/{script}\n{proc.stdout[-4000:]}')
    for f in outputs:
        rebuilt = json.loads((work/folder/f).read_bytes())
        expected = json.loads((root/folder/f).read_bytes())
        if rebuilt != expected:
            raise ValueError(f'Output mismatch for {folder}/{f}')
    print('PASS',folder,script,*args, 'outputs',len(outputs),flush=True)

def results(work,folder,script,files,args=()):
    run(work,folder,'scripts/'+script,['results/'+n for n in files],args)

def go(work,key):
    if key == '215-216':
        run(work,c21,'verify.py',['verified.json'])
        for d,s,files in [(sign,'classify.py',['classes.json']), (sign,'leaf.py',['leaf.json']),
                (sign,'independent.py',['independent.json']), (area,'prepare.py',['designs.json']),
                (area,'templates.py',['templates.json']), (area,'independent.py',['independent.json'])]:
            run(work,d,s,files)
    elif key == '217':
        for name in ['', '-one-anchor']:
            script='memory217'+name.replace('-','_')+'.py'
            stem='memory217'+name
            results(work,r17,script,[stem+'.json'])
            results(work,r17,'memory217_verify.py',[stem+'-verify.json'],[stem])
        results(work,r17,'memory217_disjoint.py',['memory217-disjoint.json'])
        results(work,r17,'memory217_disjoint_verify.py',['memory217-disjoint-verify.json'])
    elif key == '218-signed':
        results(work,r18,'memory218.py',['memory218-tables.json','memory218.json'])
        results(work,r18,'memory218_verify.py',['memory218-verify.json'])
    elif key == '218-balanced':
        results(work,balanced,'memory_geometries.py',['memory-geometries.json'])
        folder=work/balanced
        checker=work/'drat-trim'
        subprocess.run(['cc','-O2','-o',str(checker),'checker/drat-trim.c'],cwd=folder,check=True)
        for j in range(22):
            stem='memory-residual-%02d'%j
            log=folder/'results'/(stem+'-check.log')
            log.unlink()
            with log.open('w') as stream:
                subprocess.run([str(checker),'results/'+stem+'.cnf','results/'+stem+'.drat'],
                               cwd=folder,stdout=stream,stderr=subprocess.STDOUT,check=True,timeout=30)
            assert 's VERIFIED' in log.read_text()
        print('PASS 22 compiled DRAT checks',flush=True)
        results(work,balanced,'memory_forced_traces.py',['memory-forced-traces.json'])
        results(work,balanced,'memory_verify_all218.py',['memory-all218-independent.json'])
    elif key == '219-nine':
        for s,f in [('verify_classification','classification-independent'),('verify_slices','star-slices-independent'),
                    ('verify_norm9','norm9-independent')]:
            results(work,nine,s+'.py',[f+'.json'])
    elif key == '219-five':
        results(work,five,'verify_enumeration.py',['enumeration-independent.json'])
        results(work,five,'verify_catalogs.py',['catalogs-independent.json'])
        results(work,five,'verify_exclusions.py',['exclusions-independent.json','filler-obstructions-independent.json',
                                                 *['verified-%02d.json'%j for j in range(18)]])
    else:
        raise ValueError(key)

if __name__=='__main__':
    keys=['215-216','217','218-signed','218-balanced','219-nine','219-five']
    requested=sys.argv[1:] or keys
    assert set(requested)<=set(keys)
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)/'evidence'
        shutil.copytree(root,work)
        for key in requested:
            go(work,key)
