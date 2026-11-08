from pathlib import Path
import hashlib
import json

base = Path(r'C:\Users\brian\Documents\Codex\2026-11-04')
out = base / 'b-theory-noise' / 'outputs' / 'iteration_01'
paths = [
    base/'task-4/source/b-theory-self-awareness-review.html',
    base/'task-4/source/report.txt',
    base/'task-4/source/bundle/source-inventory.json',
    base/'task-4/source/bundle/READ-ME.txt',
    base/'task-4/source/bundle/mathematical_checks.py',
    base/'task-4/source/bundle/mathematical-checks.json',
    *[base/'task-2/paper'/name for name in
      ('01_foundations.tex','02_cumulative.tex','03_causal.tex','04_experiments.tex',
       '05_appendices.tex','references.bib')]
]

def item(p):
    data=p.read_bytes()
    return {'path':str(p.resolve()),'bytes':len(data),
            'sha256':hashlib.sha256(data).hexdigest()}

inventory=json.loads((base/'task-4/source/bundle/source-inventory.json').read_text(encoding='utf-8-sig'))
sources=json.loads((out/'sources.json').read_text(encoding='utf-8'))
assert len(sources['sources'])==7
results=json.loads((out/'exact_results.json').read_text(encoding='utf-8'))
assert results['independent_exhaustive_trees']==40805
assert results['topology_checks']==240
assert results['root_query_counts']=={'RF_legal':12,'all_subsets_RF_legal':6}
assert results['deterministic_optimum']['metrics']['error']['exact']=='29/125'
assert results['deterministic_optimum']['metrics']['objective']['exact']=='713/2500'
report=(out/'report.txt').read_text(encoding='utf-8')
assert '40,805' in report and '713/2500' in report and '9/100=0.09' in report
for s in sources['sources']:
    assert s['id'] in report and s['url'] in report

payload={
  'date':'2026-11-04','timezone':'Asia/Bangkok','iteration':1,'planned_iterations':3,
  'authorization':'Bounded source-backed research and local deliverables only; no external publication or unrelated thread contact.',
  'inherited_access':'Read-only. These are hashes at delivery, not an assertion of a separately captured before/after baseline.',
  'inherited_files':list(map(item,paths)),
  'inherited_inventory_records':len(inventory),
  'inherited_inventory_relevant_entries':[r for r in inventory if any(x in r['url'] for x in
     ('manuscripts-html/acquirable-predictive-models','manuscripts-html/binary-order-thinning'))],
  'source_reading_scope':'Noise and acquisition portions of the original report, supporting checks and inventory, inherited mathematical model/cumulative/cost/risk/limits, current RF manuscripts and selected primary antecedents. No full independent audit of every inherited theorem or manuscript.',
  'verification':{'python':'3.10 standard library','exact_arithmetic':'fractions.Fraction',
                  'run_command':'python outputs/iteration_01/exact_checks.py',
                  'checks':'passed','no_GPU_or_paid_API':True,
                  'git_status':'Read-only git status/diff diagnostics were attempted and reported no Git repository. No Git mutation was performed.'},
  'AI_review':'independent_ai_review.txt, internal AI review only. Hereditary-kernel proposition added subsequently and checked by direct proof plus exhaustive diamond enumeration.',
  'deliverables':[item(p) for p in sorted(out.iterdir()) if p.is_file() and p.name!='provenance.json']
}
(out/'provenance.json').write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'inherited_inventory_records':len(inventory),'deliverable_count':len(payload['deliverables'])+1,
                  'report_words':len(report.split()),'assertions':'passed'}))
