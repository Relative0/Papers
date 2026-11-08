"""Validate and package a local source edition. Does not invoke a compiler."""
from pathlib import Path
import re,json,hashlib,zipfile
H=Path(__file__).resolve().parent;B=H/'companion_note'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name,digest in json.loads((H/'prior_snapshot.json').read_text()).items():assert sha(H.parent/name)==digest,name
for folder in ['round_05','round_06']:
    p=H.parent/folder
    for name,digest in json.loads((p/'ROUND_RECORD_AND_RECEIPT.json').read_text())['files_sha256'].items():assert sha(p/name)==digest,(folder,name)
s=(B/'source/main.tex').read_text(encoding='utf-8')
labels=re.findall(r'\\label\{([^}]+)\}',s)
assert len(labels)==len(set(labels))
assert set(re.findall(r'\\ref\{([^}]+)\}',s))<=set(labels)
bibs=set(re.findall(r'\\bibitem\{([^}]+)\}',s))
cites={k for g in re.findall(r'\\cite(?:\[[^]]*\])?\{([^}]+)\}',s) for k in g.split(',')}
assert cites==bibs,(cites,bibs)
stack=[]
for what,env in re.findall(r'\\(begin|end)\{([^}]+)\}',s):
    if what=='begin':stack.append(env)
    else:assert stack.pop()==env
assert not stack and s.count(r'\[')==s.count(r'\]')
assert r'(b-r)+2^r \ge b+1' in s and 'fixed prior are exactly $b+1$' in s
assert r'\sum_xp(x)C_T(x)\ge(b+1)\sum_xp(x)=b+1' in s
assert not re.search(r'(?<!\\)\b(?:cite|begin|end)\{',s)
for p in B.rglob('*.py'):compile(p.read_text(encoding='utf-8'),str(p),'exec')
out=json.loads((H/'CHECK_RUN.json').read_text())
assert out['status']=='PASS' and out['valid_certificates']==5 and out['rejected_corruptions']==19
for name,origin in json.loads((B/'provenance/CODE_ORIGINS.json').read_text()).items():assert sha(B/name)==origin['sha256'],name
build=json.loads((B/'FINAL_BUILD_RECORD.json').read_text())
for name,digest in build['files_sha256'].items():assert sha(B/name)==digest,name
assert build['all_pages_visually_checked'] and build['pdf_pages']==7
run=json.loads((H/'CURRENT_CHECK_RUN.json').read_text())
for name,digest in run['inputs_sha256'].items():assert sha(B/name)==digest,name
assert run['result']==out
out.update(internal_labels_and_citation_keys='all resolved; not external URL verification',unique_labels=len(labels),bibliography_entries=len(bibs),prior_artifacts_unchanged=True,latex_compiled=True,pdf_included=True,pdf_pages=build['pdf_pages'],all_pages_visually_checked=build['all_pages_visually_checked'],scope='Packaging reproduction of existing cases; no new research counts.')
(B/'VERIFICATION.json').write_text(json.dumps(out,indent=2)+'\n')
manifest={str(p.relative_to(B)).replace('\\','/'):sha(p) for p in B.rglob('*') if p.is_file() and p.suffix not in {'.aux','.log','.out'} and p.name!='MANIFEST.json'}
(B/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
archive=H/'cm_lm_acquisition_companion_v1.1.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(B.rglob('*')):
        if p.is_file() and p.suffix not in {'.aux','.log','.out'}:z.write(p,'companion_note/'+str(p.relative_to(B)).replace('\\','/'))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for name,digest in manifest.items():assert hashlib.sha256(z.read('companion_note/'+name)).hexdigest()==digest
(H/'PACKAGE_RECEIPT.json').write_text(json.dumps({'status':'PASS','archive':archive.name,'archive_sha256':sha(archive),'package_files':len(manifest)+1,'prior_files_preserved':len(json.loads((H/'prior_snapshot.json').read_text())),'source_edition':'Technical report v1.1, 8 November 2026','changes':'Final hostile review corrections and evidence-bound reproduction packaging; no new research iteration','publication':'Not uploaded, published or submitted','rendering':'Direct pdflatex, two passes; seven pages visually checked; editor launcher still fails','git':'Read-only status/diff inspection; unrelated changes left untouched'},indent=2)+'\n')
print('PASS: self-contained source/code package and ZIP verified; earlier artifacts unchanged.')
