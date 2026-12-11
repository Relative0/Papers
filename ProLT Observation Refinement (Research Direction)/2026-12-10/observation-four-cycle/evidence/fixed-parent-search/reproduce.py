"""Verify the package, rebuild the finite search, and check the independent certificates."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,json,os,shutil,subprocess,sys
D=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    manifest=D/'SHA256.json'
    expected=json.loads(manifest.read_text())
    for name,sha in expected.items():assert digest(D/name)==sha,name
    with TemporaryDirectory() as tmp:
        dest=Path(tmp)
        shutil.copytree(D/'inputs',dest/'inputs')
        for name in expected:
            if name.endswith(('.py','.cpp')) and '/' not in name:shutil.copy(D/name,dest/name)
        env=dict(os.environ,PYTHONHASHSEED='23');env.pop('PYTHONOPTIMIZE',None)
        for script in ['search.py','audit.py','neighbors.py','edit_audit.py','certify.py','deletions.py','check_subsets.py']:
            subprocess.run([sys.executable,'-B',script],cwd=dest,env=env,check=True,timeout=1300)
        for p in dest.rglob('*.json'):
            name=p.relative_to(dest).as_posix()
            assert digest(p)==expected[name],name
        for name in ['graph.json','graph-audit.json','neighbors.json','edit-audit.json','deletions.json',
                     'witness/audit.json','witness/best-raw.json','witness/best-result.json','witness/best-chains.json','witness/path.json']:
            assert (dest/name).is_file(),name
    print('PASS clean build and certificate checks')
if __name__=='__main__':main()
