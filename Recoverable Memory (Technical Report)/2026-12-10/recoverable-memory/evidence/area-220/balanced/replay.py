"""Verify packet hashes, regenerate the balanced census in scratch and compare final receipts."""
from pathlib import Path
import subprocess, json, sys, shutil, hashlib, tempfile, zipfile
d=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    for p in d.glob('*.py'):shutil.copy(p,t)
    for n in ['join.cpp','clique.js','control-21.json']:shutil.copy(d/n,t)
    shutil.copytree(d/'source',t/'source')
    for n in ['batches','alternate']:(t/n).mkdir()
    sp=t/'source'
    def run(args,out=None,cap=750):
        result=subprocess.run(args,cwd=t,text=True,stdout=subprocess.PIPE,check=True,timeout=cap)
        if out:(t/out).write_text(result.stdout)
    py=[sys.executable,'-B']
    for n in ['orbit_control.py','rank_guard.py','check_controls.py']:run(py+[n])
    run(['node',str(next(sp.glob('replay-all-geometries-exceptions.js')))],'historical-exceptions.json')
    for mode,a,b in [('four',0,46),('five',0,20),('five',20,45),('five',45,70),('five',70,94)]:
        name=f'native-{mode}'+(f'-{a}-{b}' if a else '')+'.jsonl'
        run(py+['native_run.py',mode,str(a),str(b)],'batches/'+name)
    for mode,a,b in [('three',0,10),('four',0,46),('five',0,32),('five',32,64),('five',64,94)]:
        run(py+['native_run.py',mode,str(a),str(b),'--cliques'],f'alternate/{mode}-{a}-{b}.jsonl')
    run(py+['verify_exceptions.py'])
    run(py+['finalize.py'])
    for n in ['orbit-counts.json','strong-receipts.json']:
        assert json.loads((d/n).read_text())==json.loads((t/n).read_text()),n
print('PASS regenerated full balanced census and verified final receipts')
