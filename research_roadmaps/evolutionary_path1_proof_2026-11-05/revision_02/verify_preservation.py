"""Read-only checks of preserved research files; writes only this revision's receipt."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
BASE=Path(r'C:\Users\brian\Documents\Codex\2026-11-04\task-3\novelty_2026-11-04')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
records=[]
for row in json.loads((HERE/'preserved_files_before.json').read_text(encoding='utf-8-sig')):
    p=Path(row['path']); actual=digest(p)
    assert actual==row['sha256'].lower(),str(p)
    records.append({'path':str(p),'sha256':actual,'unchanged':True})
for row in json.loads((BASE/'input_manifest.json').read_text(encoding='utf-8'))['files']:
    if row['line']=='evolutionary':
        for p in [Path(row['source']),BASE/row['snapshot']]:
            actual=digest(p); assert actual==row['sha256'],str(p)
            records.append({'path':str(p),'sha256':actual,'unchanged':True})
for row in json.loads((BASE/'working_drafts/CHANGES.json').read_text(encoding='utf-8')):
    if row['line']=='evolutionary':
        p=BASE/row['file'];actual=digest(p)
        assert actual==row['sha256'],str(p)
        records.append({'path':str(p),'sha256':actual,'unchanged':True})
out={'status':'PASS','files_checked':len(records),'records':records,'scope':'No historical checks or assembly scripts were executed.'}
(HERE/'preservation_verified.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(f'PASS: {len(records)} preserved file paths match their recorded SHA-256 values.')
