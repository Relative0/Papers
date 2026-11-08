"""Final bounded verification; writes only iteration02/verification.json."""
from pathlib import Path
from fractions import Fraction as F
from datetime import datetime,timezone
import ast,hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parent
checks=[]
for name in ('exact_model.py','fetch_sources.py'):
    ast.parse((ROOT/name).read_text(encoding='utf-8'))
checks.append('Python syntax parsed')
run=subprocess.run([sys.executable,'-B',str(ROOT/'exact_model.py'),'--verify'],
                   capture_output=True,text=True,timeout=30)
assert run.returncode==0,run.stderr
checks.append(run.stdout.strip())
old=json.loads((ROOT/'iteration01_hashes.json').read_text())
prior=ROOT.parent/'iteration_01'
new={str(p.relative_to(prior)):hashlib.sha256(p.read_bytes()).hexdigest() for p in prior.rglob('*') if p.is_file()}
assert new==old
checks.append(f'All {len(old)} iteration01 files unchanged; no additions or removals')
manifest=json.loads((ROOT/'sources'/'manifest.json').read_text())
for row in manifest:
    if 'sha256' in row:assert hashlib.sha256((ROOT/'sources'/row['file']).read_bytes()).hexdigest()==row['sha256']
checks.append('All retrieved source hashes match')
data=json.loads((ROOT/'results.json').read_text())
assert data['comparisons']['updated']==data['comparisons']['compiled']
assert F(data['thresholds']['refresh_stopping'])==F(1453,3328)
assert F(data['mean_cost_frontier_h_quarter']['slope'])==F(11539,5000)
mean=data['reference_correlation_counterexample']['mean_optimal']
assert list(map(F,mean['shared_reference_error']['risk']))==[F(1,5)]*3
cost=F(3,100)+F(2,25)*F(mean['independent']['mean_references'])
error=sum(pi*F(e) for pi,e in zip((F(2,5),F(2,5),F(1,5)),mean['independent']['errors']))
assert cost==F(42117,250000) and error==F(1539,25000)
assert cost+error+F(1,16)==F(18283,62500)
checks.append('Report cost/error arithmetic and correlation counterexample verified')
table=json.loads((ROOT/'compiled_policy.json').read_text())
assert len(table)==28
checks.append('Compiled policy contains all 28 histories')
report=(ROOT/'report.txt').read_text(encoding='utf-8')
for required in ('42117/250000','0.168468','0.292528','1539/25000','11539/5000','1453/3328'):
    assert required in report,required
for banned in ('210?','105293','0.1684688','0.2926488'):
    assert banned not in report,banned
for name in ('README.txt','ai_review.txt','sources/access_notes.txt'):
    assert (ROOT/name).is_file()
checks.append('All required deliverables present')
out={'date_client':'2026-11-04','verified_utc':datetime.now(timezone.utc).isoformat(),
     'all_passed':True,'checks':checks,'report_words':len(report.split()),
     'limits':['Finite staged interface only','Internal AI review, not peer review',
               'Known reference orientation and fresh conditional independence in positive guarantees',
               'MathNet direct retrieval403; primary abstract accessed through web tool'],
     'git_commands_used':False}
(ROOT/'verification.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2))
