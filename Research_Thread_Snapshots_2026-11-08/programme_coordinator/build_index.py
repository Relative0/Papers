from pathlib import Path
import json, html, datetime
root=Path(__file__).resolve().parent
ledger=json.loads((root/'iteration_ledger.json').read_text(encoding='utf-8'))
assessment_path=root/'final_area_assessments.json'
assessments=json.loads(assessment_path.read_text(encoding='utf-8')) if assessment_path.exists() else {}
done=sum(t.get('status')=='completed' for a in ledger['areas'] for t in a['iterations'])
lines=['B-THEORY RESEARCH PROGRAMME',f'{done}/30 completed new turns across 10 distinct area threads.','Coordinator timezone: UTC. Source reports retain their original date labels.','']
lines+=['Method: read the full original report and its supporting bundle; separate overlapping tools from distinct research questions; read each completed answer before choosing its next prompt. Inherited work does not count toward the three new turns.','All mathematical claims below are scoped to the formal models in their reports. Exact finite checks corroborate proofs; AI adversarial reviews are not external peer review. Literature searches are targeted, not priority certification.','']
for a in ledger['areas']:
 lines += [a['title'].upper(), 'Thread: '+a['threadId'], 'Scope: '+a['scope']]
 if a['key'] in assessments:
  v=assessments[a['key']]
  for k in ['outcome','qualification','novelty','open']:
   if v.get(k):lines.append(k.capitalize()+': '+v[k])
 for t in sorted(a['iterations'],key=lambda t:t['number']):
  lines.append(f"Iteration {t['number']}: {t.get('status','unknown')} | turn {t.get('turnId','not yet recorded')}")
  if t.get('report'):lines.append('Report: '+t['report'])
  if t.get('assessment'):lines.append('Coordinator assessment: '+t['assessment'])
 lines.append('')
lines += ['AUDIT FILES','iteration_ledger.json: exact prompts, actual turn IDs, answers, completion times, findings and report hashes.','scope_map.json and COVERAGE_AND_METHOD.txt: original-source mapping and grouping rationale.','program_verification.json: turn count, artifact availability and preservation checks.','PROCESS_NOTES.txt: continuity workarounds and process limitations.','']
body='\n'.join(lines)
(root/'RESEARCH_PROGRAMME.txt').write_text(body,encoding='utf-8')
def link_paths(line):
 if line.startswith('Report: '):
  p=Path(line[8:]);return 'Report: <a href="'+html.escape(p.as_uri())+'">'+html.escape(str(p))+'</a>'
 return html.escape(line)
page='<!doctype html><html><head><meta charset="utf-8"><title>B-Theory research programme</title><style>body{max-width:1050px;margin:48px auto;padding:0 24px;font:16px/1.6 system-ui;color:#172232;background:#f8fafc}h1{font-size:34px}pre{white-space:pre-wrap;font:inherit}a{color:#1557a0}</style></head><body><h1>B-Theory research programme</h1><pre>'+ '\n'.join(link_paths(x) for x in lines[1:])+'</pre></body></html>'
(root/'RESEARCH_PROGRAMME.html').write_text(page,encoding='utf-8')
print(f'Index updated: {done}/30 completed turns.')
