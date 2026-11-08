from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
ledger=json.loads((root/'iteration_ledger.json').read_text(encoding='utf-8'))
issues=[]
threads=[a['threadId'] for a in ledger['areas']]
turns=[]
for a in ledger['areas']:
 done=[t for t in a['iterations'] if t.get('status')=='completed']
 if len(done)!=3: issues.append(a['key']+': '+str(len(done))+'/3 completed')
 for t in done:
  turns.append(t['turnId'])
  p=Path(t.get('report',''))
  if not p.is_file(): issues.append('Missing report '+str(p))
  if t.get('report_sha256') and p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()!=t['report_sha256']: issues.append('Report hash changed '+str(p))
 final_history=root/'history_final'/(a['key']+'.json')
 if final_history.exists():
  hist=json.loads(final_history.read_text(encoding='utf-8'))['turns']
  if len(hist)!=3 or any(t['status']!='completed' for t in hist): issues.append(a['key']+': final history does not show exactly three completed turns')
  ordered=sorted(hist,key=lambda t:t['startedAt'])
  if {t['id'] for t in hist}!={t['turnId'] for t in done}: issues.append(a['key']+': ledger/history turn IDs differ')
  for before,after in zip(ordered,ordered[1:]):
   if before['completedAt'] is None or after['startedAt']<before['completedAt']: issues.append(a['key']+': research turns overlap')
 elif len(done)==3: issues.append(a['key']+': final history audit not yet saved')
if len(set(threads))!=10: issues.append('Expected 10 distinct threads')
if len(turns)!=len(set(turns)): issues.append('Duplicate completed turn ID')
preserved={}
for name,base in [('inherited_self_diagnosis_hashes.json',root.parent/'task-2'),('first_round_sha256.json',None),('second_round_sha256.json',None),('third_round_sha256.json',None)]:
 expected=json.loads((root/name).read_text(encoding='utf-8')); changed=[]
 for key,want in expected.items():
  p=base/key if base else Path(key)
  if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=want: changed.append(str(p))
 preserved[name]={'files':len(expected),'changed':changed}
 issues.extend('Preservation mismatch '+p for p in changed)
result={'completed_turns':len(turns),'distinct_threads':len(set(threads)),'preservation':preserved,'issues':issues,'complete':not issues}
(root/'program_verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))

