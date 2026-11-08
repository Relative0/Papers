"""Reproduce bundled evidence in a disposable workspace; no third-party packages."""
from pathlib import Path
from itertools import product
import json,shutil,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1]

def matrix_checks():
    # Mathematical checks retained from round03/check_worked.py, without its
    # obsolete manuscript-path and text-generation responsibilities.
    def mm(a,b):return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(2))%2 for j in range(2)) for i in range(2))
    def frame(g):return ((g,1-g),(1-g,g))
    def pair(u,m,v):return sum((u,1-u)[i]*m[i][j]*(v,1-v)[j] for i,j in product(range(2),repeat=2))%2
    for p,q,g,u,v in product((0,1),repeat=5):
        m=mm(mm(frame(p),((1,0),(0,0))),frame(q))
        assert m==((p*q,p*(1-q)),((1-p)*q,(1-p)*(1-q)))
        assert pair(u,m,v)==int(u==p and v==q)
        assert pair(p,m,q)==1 and pair(1,m,1)==p*q
        c=mm(mm(frame(g),((1,0),(0,1))),frame(g))
        assert c==((1,0),(0,1)) and (p,pair(1,c,1))==(p,1)
    return 32

def main():
    out={'status':'PASS','matrix_valuations':matrix_checks(),'reproduced':[]}
    with tempfile.TemporaryDirectory(prefix='cm_lm_report_') as folder:
        tmp=Path(folder)
        for p in (ROOT/'code').glob('*.py'):shutil.copyfile(p,tmp/p.name)
        jobs=[('static_selection.py','results.json','static_results.json'),
              ('adaptive_acquisition.py','results.json','adaptive_results.json'),
              ('test_certificates.py','certificate_results.json','certificate_results.json'),
              ('leaf_audit.py','leaf_audit_results.json','leaf_audit_results.json')]
        for script,generated,expected in jobs:
            subprocess.run([sys.executable,'-B',str(tmp/script)],cwd=tmp,check=True,capture_output=True,text=True)
            assert json.loads((tmp/generated).read_text())==json.loads((ROOT/'evidence'/expected).read_text()),script
            out['reproduced'].append(script)
        assert json.loads((tmp/'certificate_fixtures.json').read_text())==json.loads((ROOT/'evidence/certificate_fixtures.json').read_text())
        cert=json.loads((tmp/'certificate_results.json').read_text())
        out.update(valid_certificates=len(cert['accepted']),rejected_corruptions=len(cert['rejected']))
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
