from pathlib import Path
import json,zipfile,hashlib
r=Path(__file__).resolve().parent
ledger=json.loads((r/'iteration_ledger.json').read_text(encoding='utf-8'))
if not all(sum(t.get('status')=='completed' for t in a['iterations'])==3 for a in ledger['areas']):
 raise SystemExit('Refusing to build a final bundle before all 30 turns complete.')
items={}
for p in r.iterdir():
 if p.is_file() and p.suffix.lower() in {'.txt','.html','.json','.py','.csv'} and not p.name.startswith('coordinator_checkpoint_') and p.name!='bundle_verification.json':
  items['coordination/'+p.name]=p
for folder in ['sent','received','history_final']:
 for p in (r/folder).rglob('*'):
  if p.is_file():items['coordination/'+p.relative_to(r).as_posix()]=p
allowed={'.txt','.html','.json','.py','.csv','.tsv','.png','.svg','.bin'}
for a in ledger['areas']:
 out=r.parent/('b-theory-'+a['key'])/'outputs'
 for n in (1,2,3):
  folder=out/f'iteration_{n:02d}'
  for p in folder.rglob('*'):
   if not p.is_file() or p.suffix.lower() not in allowed or '__pycache__' in p.parts:continue
   rel=p.relative_to(folder)
   # Include authored source inventories, but not captured third-party texts.
   in_source=any('source' in part.lower() for part in rel.parts[:-1])
   if in_source and p.suffix.lower()!='.json':continue
   if any(token in p.name.lower() for token in ['_full.txt','_readable.txt','snapshot']):continue
   items[f'areas/{a["key"]}/iteration_{n:02d}/'+rel.as_posix()]=p
manifest={name:{'source_path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for name,p in sorted(items.items())}
notes='This is an audit bundle of authored reports, code, certificates and source inventories. Third-party full-text captures and nested archives are excluded. Some scripts retain original workspace dependencies and paths; consult each README and source inventory before reproduction. The original workspaces are preserved. Read coordination/COORDINATOR_ERRATA.txt alongside the area reports. Internal AI review is not peer review.\n'
target=r/'B-Theory-three-iteration-research.zip'
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as z:
 z.writestr('READ-ME.txt',notes)
 z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
 for name,p in sorted(items.items()):z.write(p,name)
with zipfile.ZipFile(target) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(items)+2
result={'archive':str(target),'files':len(items)+2,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'integrity':'passed','portable_reproduction':'Some scripts retain original workspace dependencies; see READ-ME.'}
(r/'bundle_verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
