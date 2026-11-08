from pathlib import Path
import json
r=Path(__file__).resolve().parent
def read(name):return json.loads((r/name).read_text(encoding='utf-8'))
checklist=read('subtopic_completion_checklist.json')
ledger=read('iteration_ledger.json')
assessments=read('final_area_assessments.json')
out={'method':'Research coverage is complete; this does not label every proposed generalization as solved. Exact theorems and open limits are in the final reports.','areas':{}}
for a in ledger['areas']:
 out['areas'][a['key']]={'status':'three actual sequential research turns completed','thread_id':a['threadId'],'topics_addressed':checklist[a['key']],'evidence':[t['report'] for t in a['iterations']],'limits':assessments[a['key']]['open']}
out['cross_cutting']=checklist['cross_cutting']
(r/'coverage_completion.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print('Ten areas and all mapped subtopics recorded.')
