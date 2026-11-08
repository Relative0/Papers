from pathlib import Path
import hashlib,json,subprocess,sys,ast
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
ast.parse((ROOT/'exact_frontier.py').read_text())
run=subprocess.run([sys.executable,'-B',str(ROOT/'exact_frontier.py'),'--verify'],capture_output=True,text=True,timeout=30)
assert run.returncode==0,run.stderr
old=json.loads((ROOT/'prior_hashes.json').read_text());now={}
for name in ('iteration_01','iteration_02'):
    for p in (ROOT.parent/name).rglob('*'):
        if p.is_file():now[str(p.relative_to(ROOT.parent))]=hashlib.sha256(p.read_bytes()).hexdigest()
assert old==now
data=json.loads((ROOT/'results.json').read_text())
assert data['certificate_count']==14 and data['threshold']=='3/40'
assert data['frontiers'][1]['robust_max_coverage']=='11/16'
assert data['frontiers'][3]['robust_max_coverage']=='3/5'
assert data['frontiers'][4]['robust_max_coverage']=='0'
for f in ('report.txt','video_script.txt','ai_review.txt','README.txt'):assert (ROOT/f).is_file()
out={'date_client':'2026-11-04','utc':datetime.now(timezone.utc).isoformat(),'all_passed':True,
 'certificate_verification':run.stdout.strip(),'prior_files_preserved':len(old),
 'report_words':len((ROOT/'report.txt').read_text().split()),
 'video':'Script/storyboard only; no rendered or published video',
 'limits':['Worst-mode frontier; robust prior-average optimum open','Declared single-episode interface',
 'Internal AI review, not external peer review','Novelty qualified'],
 'git_commands_used':False,'fourth_iteration_started':False}
(ROOT/'verification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
