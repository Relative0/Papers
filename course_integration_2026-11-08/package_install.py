"""Install only staged, scoped local-site additions; reject concurrent edits."""
from prepare import H, SITE, STAGE, B, SOURCE, sha
from pathlib import Path
import json,shutil,zipfile,subprocess,sys
lab=H/'lab/observable_answers_lab';lab.mkdir(parents=True,exist_ok=True)
for src,name in [(H/'worked_lab.py','worked_lab.py'),(B/'code/policy_checker.py','policy_checker.py')]:shutil.copyfile(src,lab/name)
(lab/'README.txt').write_text('''Observable Answers worked course lab - 8 November 2026
Python 3.10+, standard library only. From this folder: python -B worked_lab.py
Unit execution/installation prices are used for the address example; the gate
uses execution prices 0,1 and installation prices 1,1. These differ from some
reviewed companion fixtures. The original verifier is copied unchanged from
technical report v1.1. Verification certifies validity and costs, not optimality.
Three deliberately invalid certificates are expected to be rejected.
No network or paid service is used. Distribution license remains for the author
to select before public release; this preparation grants no open-source license.
''')
out=subprocess.run([sys.executable,'-B',str(lab/'worked_lab.py')],cwd=lab,check=True,capture_output=True,text=True)
(H/'lab-result.txt').write_text(out.stdout);print(out.stdout)
archive=STAGE/'public/manuscripts-html/observable-answers/working-lab-v1.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in lab.iterdir():z.write(p,'observable_answers_lab/'+p.name)
guides=[SITE/'VIDEO_AGENT_GUIDE.md',SITE/'VIDEO_PRODUCTION_DIRECTIVES.md',SITE/'video-guidance/FEEDBACK_AND_FAILURES.md',SITE/'video-guidance/job-template.json',SITE/'paper-overview-drafts/PRODUCTION_PROCESS.md']
prod=Path(r'C:\Users\brian\Documents\Codex\2026-11-04\task\video-production-20261105')
controls=[prod/'directives-manifest.json',prod/'pipeline/REBUILD.md']+sorted(prod.glob('production-lessons-v*.json'))
record={'date':'2026-11-08','source_chat':{'title':'Continue B-Theory self-awareness','id':'01a1b002-918d-7992-9780-a7e994b5a38f','evidence':'Read the chat handoff: names the five guide files and production controls. Historical statements are not current production approvals.'},'corroborating_chat':{'title':'Find video creation instructions','id':'01a1ad00-2c85-71f0-a87d-2489d20e9be5'},'guides':[{'path':str(p),'sha256':sha(p)} for p in guides], 'existing_production_controls':[{'path':str(p),'sha256':sha(p)} for p in controls if p.is_file()], 'instructions_for_later':'Read current guide, directives, feedback, job template and process; recheck newer production-lessons versions and active production records. Use new scoped scene contracts and claim sources for this course. Do not inherit another task budget, voice decision, completion status or release approval. No videos or paid production authorized by this integration.'}
(H/'VIDEO_GUIDANCE_LOCATIONS.json').write_text(json.dumps(record,indent=2)+'\n')
(H/'VIDEO_HANDOFF.txt').write_text('''VIDEO PREPARATION HANDOFF - Observable Answers
No video scripts or media produced in this text-course phase.
Start with Website/VIDEO_AGENT_GUIDE.md (v2, 19 October 2026), then
VIDEO_PRODUCTION_DIRECTIVES.md, video-guidance/FEEDBACK_AND_FAILURES.md,
video-guidance/job-template.json, paper-overview-drafts/PRODUCTION_PROCESS.md.
Exact absolute paths and current hashes: VIDEO_GUIDANCE_LOCATIONS.json.
Continue B-Theory self-awareness uses the five guides plus frozen snapshots,
directives-manifest.json, pipeline/REBUILD.md and production-lessons-v*.json
in the separately recorded Codex production folder. Do not mutate that tree.
For this course use the reviewed v1.1 report and validated lab as claim sources.
Teach one mechanism per scene; distinguish information, execution and install
costs. Use word anchors and first-use equation locators, conceal prediction
answers until the pause, preserve stable geometry and exact target highlights.
Measure timing against actual audio; align captions and inspect encoded output.
Distinguish automated tests, frame inspection, direct listening, continuous
audiovisual review and human review. Record actual evidence, never imply one
kind establishes another. Prior handoff specifies two script review/edit rounds
and two actual encoded-video review/edit rounds; reconfirm applicable scope
before starting this course's production. No production budget transfers here.
''')
# Freeze integration state to avoid overwriting the other active chat's edits.
manifest={str(p.relative_to(STAGE)).replace('\\','/'):sha(p) for p in STAGE.rglob('*') if p.is_file() and 'before' not in p.relative_to(STAGE).parts}
previous=json.loads((H/'installed-files.json').read_text()) if (H/'installed-files.json').exists() else {}
for name in manifest:
 dst=SITE/name;before=STAGE/'before'/name
 if dst.is_file() and sha(dst)==manifest[name]:continue
 if dst.is_file() and previous.get(name)==sha(dst):continue
 if before.is_file():assert dst.read_bytes()==before.read_bytes(),f'Concurrent edit: {name}'
 else:assert not dst.exists(),f'Unexpected existing path: {name}'
for name in manifest:
 dst=SITE/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(STAGE/name,dst)
(H/'installed-files.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Installed',len(manifest),'scoped files; shared originals preserved in stage/before.')
