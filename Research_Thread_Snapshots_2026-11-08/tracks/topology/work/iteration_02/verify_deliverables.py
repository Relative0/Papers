from pathlib import Path
import json,hashlib,zipfile

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs'/'iteration_02'
prior=ROOT/'outputs'/'iteration_01'
old=json.loads((prior/'deliverables.json').read_text())
for row in old:
 p=prior/row['name']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],p

checks=json.loads((OUT/'checks.json').read_text())
assert checks['status']=='all assertions passed'
assert checks['script_sha256']==hashlib.sha256((OUT/'exact_checks.py').read_bytes()).hexdigest()
with zipfile.ZipFile(OUT/'source_snapshots.zip') as z:
 assert z.testzip() is None
 assert len(z.namelist())==13

counts=checks['exhaustive_naturally_labelled_height_at_most_two']
summary={'deliverable_integrity':'passed','iteration_01_deliverables_preserved':len(old),
 'total_exhaustive_profiles':sum(r['profiles'] for r in counts),
 'total_qualifying_profiles':sum(r['no_three_deleted_edges'] for r in counts),
 'total_neutral_qualifying_profiles':sum(r['neutral_and_collapsible'] for r in counts),
 'report_words':len((OUT/'report.txt').read_text(encoding='utf-8').split()),
 'script_sha256':checks['script_sha256'],'cpu_seconds':checks['runtime_seconds']}
(OUT/'verification_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
manifest=[{'name':p.name,'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
          for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='deliverables.json']
(OUT/'deliverables.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
