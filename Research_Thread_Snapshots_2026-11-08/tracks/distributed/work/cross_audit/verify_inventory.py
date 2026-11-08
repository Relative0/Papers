import json,hashlib,datetime,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs/cross_thread_audit'
errors=[]; checked=0; passages=0
def verify(obj):
    global checked,passages
    if isinstance(obj,dict):
        if 'path' in obj and 'sha256' in obj and 'bytes' in obj:
            p=Path(obj['path'])
            if not p.exists(): errors.append('Missing: '+str(p))
            elif hashlib.sha256(p.read_bytes()).hexdigest()!=obj['sha256']: errors.append('Changed: '+str(p))
            else:
                checked+=1
                if obj.get('passages'):
                    lines=p.read_text(encoding='utf-8-sig',errors='replace').splitlines()
                    for x in obj['passages']:
                        passages+=1
                        if '\n'.join(lines[x['start_line']-1:x['end_line']])!=x['text']: errors.append('Passage mismatch: '+str(p))
        for value in obj.values(): verify(value)
    elif isinstance(obj,list):
        for value in obj: verify(value)
for name in ['evidence_inventory.json','video_inventory.json']:
    verify(json.loads((OUT/name).read_text(encoding='utf-8')))
videos=json.loads((OUT/'video_inventory.json').read_text(encoding='utf-8'))
gates=[v for v in videos['episodes'] if 'gate' in v]
locks=[x for v in gates for x in v.get('locked_file_checks',[])]
for v in gates:
    if not v.get('gate_matches_ledger'): errors.append('Gate mismatch: '+v['id'])
    if not v.get('video_exists'): errors.append('Missing media: '+v['id'])
for item in locks:
    if not item['matches']: errors.append('Lock mismatch: '+item['path'])
report=(OUT/'AUDIT_AND_RESEARCH_PLAN.txt').read_text(encoding='utf-8')
body=html.escape(report)
# A local reading copy; no remote assets or publication.
(OUT/'AUDIT_AND_RESEARCH_PLAN.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>B-Theory evidence audit</title><style>body{margin:40px auto;max-width:940px;padding:0 24px;color:#172433;background:#faf9f6}pre{font:17px/1.6 Georgia,serif;white-space:pre-wrap;overflow-wrap:anywhere}h1{font:30px Georgia,serif}</style><h1>Being, Becoming and MIND</h1><pre>'+body+'</pre></html>',encoding='utf-8')
result=dict(verified_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='PASS' if not errors else 'FAIL',source_bindings_checked=checked,exact_passages_checked=passages,video_gates_checked=len(gates),script_lock_members_checked=len(locks),errors=errors,scope='Source existence, byte bindings, quoted passages and saved gate/lock records only; no mathematical experiments, media playback, human peer review or novelty certification',deliverables=[dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='audit_verification.json'])
(OUT/'audit_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='deliverables'},indent=2))
