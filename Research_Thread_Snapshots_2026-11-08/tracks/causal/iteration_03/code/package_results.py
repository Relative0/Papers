"""Verify historical hashes and package local results without altering history."""
from pathlib import Path
import hashlib, json, shutil, zipfile

ROOT=Path(__file__).resolve().parents[1]
WORKSPACE=ROOT.parent
OUT=WORKSPACE/'outputs'/'iteration_03'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    inherited=json.loads((ROOT/'sources'/'inherited-before.json').read_text(encoding='utf-8-sig'))
    checks=[]
    for row in inherited:
        p=Path(row['path'])
        checks.append({'path':str(p),'bytes_before':row['bytes'],'bytes_after':p.stat().st_size,
                       'sha256_before':row['sha256'],'sha256_after':digest(p),
                       'unchanged':p.stat().st_size==row['bytes'] and digest(p)==row['sha256']})
    assert all(row['unchanged'] for row in checks)
    preservation={'inherited_files_checked':len(checks),'all_byte_for_byte_unchanged':True,
                  'method':'SHA-256 and byte length; baseline taken before iteration 03 edits',
                  'files':checks}
    (ROOT/'checks'/'preservation.json').write_text(json.dumps(preservation,indent=2),encoding='utf-8')
    copies={'report.txt':'report.txt','video-transcript.txt':'video-transcript.txt',
            'checks/exact-results.json':'exact-results.json','checks/video-check.json':'video-check.json',
            'checks/preservation.json':'preservation.json','sources/source-log.json':'source-log.json',
            'review/review.txt':'AI-review.txt'}
    for source,dest in copies.items():
        shutil.copyfile(ROOT/source,OUT/dest)
    archive=OUT/'causal-diagnosis-three-iteration-research.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for dirname in ('iteration_01','iteration_02','iteration_03'):
            for p in sorted((WORKSPACE/dirname).rglob('*')):
                if p.is_file() and '__pycache__' not in p.parts:
                    z.write(p,p.relative_to(WORKSPACE).as_posix())
        z.write(OUT/'repair-order-explainer.webm','media/repair-order-explainer.webm')
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        # Verify exact source/report bytes of every packaged historical working file.
        verified=0
        for dirname in ('iteration_01','iteration_02'):
            for p in (WORKSPACE/dirname).rglob('*'):
                if p.is_file() and '__pycache__' not in p.parts:
                    assert z.read(p.relative_to(WORKSPACE).as_posix())==p.read_bytes()
                    verified+=1
        entries=len(z.infolist())
    files=[{'name':p.name,'bytes':p.stat().st_size,'sha256':digest(p)}
           for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='delivery-manifest.json']
    manifest={'iteration':3,'of':3,'status':'complete; no fourth iteration started',
              'inherited_files_preserved':len(checks),'historical_working_files_verified_in_zip':verified,
              'zip_entries':entries,'files':files,
              'qualifications':['Internal AI review, not external peer review',
                                'Publication priority unestablished','Finite synthetic models; no physical validation']}
    (OUT/'delivery-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in manifest.items() if k!='files'},indent=2))

if __name__=='__main__':main()
