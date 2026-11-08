"""Copy closed new mathematics and preserve the old edition as history."""
from pathlib import Path
import json,hashlib,shutil,difflib
R=Path(__file__).resolve().parents[1];M=R.parent/'minimax-continuation-2026-11-07'
D=R/'evidence/round2';assert not D.exists();D.mkdir()
for number in ('06','07'):
    shutil.copytree(M/'iterations'/number,D/'iterations'/number,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
for name in ('RESEARCH-LEDGER.json','AUTHORIZATION-AND-ACCOUNTING.txt'):
    shutil.copyfile(M/name,D/name)
shutil.copytree(M/'status-reconciliation-2026-11-07',D/'status-reconciliation-2026-11-07')
old=R.parent/'companion-manuscript-v0.2.3-2026-11-07/paper';diff=[]
for p in sorted((R/'paper').glob('*.tex')):
    before=(old/p.name).read_text(encoding='utf-8').splitlines(True) if (old/p.name).exists() else []
    diff+=list(difflib.unified_diff(before,p.read_text(encoding='utf-8').splitlines(True),fromfile='v0.2.3/'+p.name,tofile='v0.2.4/'+p.name))
(R/'verification/source-diff.patch').write_text(''.join(diff),encoding='utf-8')
hashes={p.relative_to(D).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in D.rglob('*') if p.is_file()}
(R/'verification/round2-evidence-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
print('Copied',len(hashes),'new mathematical/audit inputs; old sources untouched')
