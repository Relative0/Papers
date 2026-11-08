from pathlib import Path
import json,hashlib,datetime
root=Path(__file__).resolve().parent
checkpoints=sorted(root.glob('coordinator_checkpoint_*.json'))
base=json.loads(checkpoints[-1].read_text(encoding='utf-8'))
for a in base['areas']:
 for n in (1,2,3):
  old=next((v for v in a['iterations'] if v.get('number')==n),None)
  rec=root/'received'/a['key']/('iteration_%02d.json'%n)
  sent=root/'sent'/a['key']/('iteration_%02d.txt'%n)
  if not old and not rec.exists() and not sent.exists(): continue
  if not old:
   old={'number':n}; a['iterations'].append(old)
  if sent.exists(): old['prompt']=sent.read_text(encoding='utf-8')
  if rec.exists():
   old.update(json.loads(rec.read_text(encoding='utf-8')))
   p=Path(old.get('report',''))
   if p.is_file(): old['report_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
base['last_refreshed_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
base['progress']={a['key']:sum(x.get('status')=='completed' for x in a['iterations']) for a in base['areas']}
(root/'iteration_ledger.json').write_text(json.dumps(base,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(base['progress']))
first=root/'first_round_sha256.json'
if not first.exists():
 hashes={}
 for a in base['areas']:
  p=root.parent/('b-theory-'+a['key'])/'outputs'/'iteration_01'
  for f in p.rglob('*'):
   if f.is_file() and '__pycache__' not in f.parts:
    hashes[str(f)]=hashlib.sha256(f.read_bytes()).hexdigest()
 first.write_text(json.dumps(hashes,indent=2),encoding='utf-8')
 print('First-round preserved files:',len(hashes))

