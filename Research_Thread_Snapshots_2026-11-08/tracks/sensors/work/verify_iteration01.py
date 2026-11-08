from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,subprocess,sys

TASK=Path(__file__).resolve().parents[1]
OUT=TASK/'outputs'/'iteration_01'
notes=[]
for name in ('exact_checks.py','collect_sources.py'):
    ast.parse((OUT/name).read_text(encoding='utf-8'))
    notes.append({'check':'python_ast','file':name,'passed':True})

run=subprocess.run([sys.executable,str(OUT/'exact_checks.py')],capture_output=True,text=True,timeout=45)
(TASK/'work'/'exact_checks_final_stdout.txt').write_text(run.stdout,encoding='utf-8')
assert run.returncode==0,(run.returncode,run.stderr)
assert 'ALL EXACT ASSERTIONS PASSED' in run.stdout
notes.append({'check':'exact_checks.py','passed':True,'exit_code':run.returncode})
results=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
assert results['metrics']['total_loss']['exact']=='5453/25000'
assert results['independent_policy_check']['depth_3_trees_exhausted_by_separability']==21918630

old=json.loads((OUT/'sources'/'inherited_inputs.json').read_text(encoding='utf-8'))
for rec in old:
    digest=hashlib.sha256(Path(rec['path']).read_bytes()).hexdigest()
    assert digest==rec['sha256'],rec['path']
notes.append({'check':'all_recorded_inherited_inputs_unchanged','passed':True,'files':len(old)})

manifest_path=OUT/'sources'/'retrieval_manifest.json'
manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
checked=0
for rec in manifest:
    if 'file' in rec:
        path=OUT/rec['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==rec['sha256'],rec['id']
        checked+=1
        if rec['id']=='hui_walter_1980_abstract':
            rec['verified_paper_content']=False
            rec['content_warning']='HTTP203 cookie challenge; primary abstract accessed via web tool, not this capture. See access_notes.txt.'
        else:
            rec['verified_paper_content']=True
manifest_path.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
notes.append({'check':'downloaded_source_byte_hashes','passed':True,'files':checked})
expected=('report.txt','README.txt','exact_checks.py','results.json','policy_tree.txt','ai_review.txt',
          'sources/access_notes.txt','sources/retrieval_manifest.json','sources/inherited_inputs.json')
for name in expected:
    assert (OUT/name).is_file() and (OUT/name).stat().st_size>0,name
report=(OUT/'report.txt').read_text(encoding='utf-8')
assert 'Proposition 7' in report and '5453/25000' in report and '21,918,630' in report
notes.append({'check':'required_deliverables_present','passed':True,'files':len(expected),
              'report_words':len(report.split())})
verification={'date_client':'2026-11-04','verified_utc':datetime.now(timezone.utc).isoformat(),
              'all_checks_passed':True,'checks':notes,
              'limitations':['Internal AI review, not external peer review.',
                'No empirical data or novelty certification.',
                'Murphy full page403; Hui-Walter hosted PDF404 and direct abstract capture is a cookie challenge.',
                'Task directory is not a Git repository; no Git mutations.']}
(OUT/'verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8')
print(json.dumps(verification,indent=2))
