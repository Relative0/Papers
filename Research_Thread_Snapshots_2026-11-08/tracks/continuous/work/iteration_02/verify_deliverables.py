from pathlib import Path
from fractions import Fraction as F
import hashlib, json

base=Path(__file__).resolve().parents[2]
root=base/'outputs'/'iteration_02'
previous=base/'outputs'/'iteration_01'
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
data=load(root/'checks_final.json')
sources=load(root/'source_registry.json')
assert data['status']=='PASS' and data['script_sha256']==digest(root/'checks.py')
assert data['independent_moment_oracle_agrees']
assert data['history_policy_trace_results'][-1]['actual_trace_TV']=='1/8'
assert 1-F(99,100)**5==F(490099501,10000000000)
for name,expected in sources['iteration_01_start_hashes'].items():
    assert digest(previous/name)==expected
old_manifest=load(previous/'evidence_manifest.json')
for item in old_manifest['files']:
    assert digest(previous/item['path'])==item['sha256']
inherited=load(previous/'sources'/'source_registry.json')['local_inherited_reads']
for item in inherited: assert digest(Path(item['path']))==item['sha256']
report=(root/'report.txt').read_text(encoding='utf-8')
for item in sources['sources']: assert item['url'] in report
assert len(report.split())>3500
files=sorted(p for p in root.iterdir() if p.is_file() and p.name!='evidence_manifest.json')
manifest={'status':'PASS','date':'2026-11-04','timezone':'Asia/Bangkok','iteration':2,
          'final_run_script_hash_matches':True,'report_word_count':len(report.split()),
          'iteration_01_start_hashes_preserved':3,
          'iteration_01_prior_manifest_file_hashes_preserved':len(old_manifest['files']),
          'inherited_original_file_hashes_preserved':len(inherited),
          'analytic_refinement_bound_eta_1_over_250_H5':'490099501/10000000000',
          'files':[{'name':p.name,'bytes':p.stat().st_size,'sha256':digest(p)} for p in files],
          'git_commands':'None; explicitly prohibited by the task.',
          'review_status':'Fresh independent AI review, not external peer review.'}
with (root/'evidence_manifest.json').open('x',encoding='utf-8') as f:
    json.dump(manifest,f,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in manifest.items() if k!='files'},indent=2))
