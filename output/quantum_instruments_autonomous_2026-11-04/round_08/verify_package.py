"""Verify final review/preservation evidence and inventory current artifacts."""
from pathlib import Path
import hashlib,json,re
P=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
prior=json.loads((P/'PRIOR_HASHES.json').read_text())
for name,expected in prior.items():assert digest(P.parent/name)==expected,name
initial=json.loads((P/'review_input/SNAPSHOT_SHA256.json').read_text())
for name,expected in initial.items():assert digest(P/'review_input'/name)==expected,name
final=json.loads((P/'audit/final_reviewed/SNAPSHOT_SHA256.json').read_text())
for name,expected in final.items():
    assert digest(P/'audit/final_reviewed'/name)==expected,name
    assert digest(P/name)==expected,name
report=(P/'audit/FINAL_AUDIT.txt').read_text()
assert 'ACCEPT' in report or 'PASS' in report
for name in ('manuscript.tex','manuscript.txt'):
    assert digest(P/name) in report, name
validation=json.loads((P/'validation_results.json').read_text())
assert validation['status']=='PASS'
assert [x['n'] for x in validation['actual_printed_examples']]==[3,4]
assert sum(x['input_tree_evaluations'] for x in validation['actual_printed_examples'])==88
assert (P/'audit/targeted_results.json').exists()
assert json.loads((P/'audit/targeted_results.json').read_text())['status']=='PASS'
for name in ('manuscript.txt','references.bib','reference_metadata.json'):
    assert (P/name).read_bytes()==(P/'verification/text_reproduction'/name).read_bytes()
result={'status':'PASS','earlier_files_preserved':len(prior),
        'initial_snapshot_preserved':True,'final_reviewed_files':final,
        'parent_source_table_text_validation':'PASS','printed_tree_input_evaluations':88,
        'labels':validation['labels'],'resolved_references':validation['resolved_references'],
        'bibliography_keys':validation['bibliography_keys'],
        'scope':'Package integrity; mathematical evidence classified in final audit and reproducibility guide.'}
(P/'package_validation.json').write_text(json.dumps(result,indent=2)+'\n')
manifest=[{'path':str(p.relative_to(P)),'sha256':digest(p),'bytes':p.stat().st_size}
          for p in sorted(P.rglob('*')) if p.is_file() and p.name!='MANIFEST_SHA256.json']
(P/'MANIFEST_SHA256.json').write_text(json.dumps(manifest,indent=2)+'\n')
for row in manifest:assert digest(P/row['path'])==row['sha256']
print(json.dumps(result,indent=2));print('Final files inventoried:',len(manifest))
