from pathlib import Path
import json,html
r=Path(__file__).resolve().parent
ledger=json.loads((r/'iteration_ledger.json').read_text(encoding='utf-8'))
ass=json.loads((r/'final_area_assessments.json').read_text(encoding='utf-8'))
n=sum(t.get('status')=='completed' for a in ledger['areas'] for t in a['iterations'])
intro=[f'{n} of 30 new research turns completed in ten distinct area threads.',
'The full original Extend B-Theory self-awareness report and bundle were read. Its six headlines were expanded into ten non-overlapping areas: the topology headline contains two distinct questions, and the full report also proposes distributed models, typed self-prediction and identity through change.',
'Each new question was chosen after reading the actual preceding answer. Inherited papers and within-turn reviewer exchanges were not counted as new iterations. The causal line builds on the finished 18-page self-diagnosis paper; the separate Mathematical-Papers novelty investigation was left independent.',
'The central distinction is between a result derived in these formal models and historical novelty. Every area compares primary antecedents. Most general ingredients are established; specialized constructions and sharp examples remain candidates for specialist priority review. Internal AI review is not external peer review.']
txt=['B-THEORY: THREE-ITERATION RESEARCH SUMMARY','4 November 2026, coordinator timezone UTC','']+intro+['']
cards=[]
for a in ledger['areas']:
 v=ass.get(a['key'],{})
 final=next((t for t in a['iterations'] if t['number']==3 and t.get('status')=='completed'),None)
 txt += [a['title'].upper()]
 for k in ['outcome','qualification','novelty','open']:
  if v.get(k):txt.append(k.capitalize()+': '+v[k])
 if final:txt.append('Final report: '+final['report'])
 else:txt.append('Final report: pending')
 txt += ['Thread: '+a['threadId'],'']
 card='<section><h2>'+html.escape(a['title'])+'</h2>'
 for k,label in [('outcome','Result'),('qualification','Scope'),('novelty','Novelty'),('open','Open')]:
  if v.get(k):card+='<p><strong>'+label+':</strong> '+html.escape(v[k])+'</p>'
 if final:card+='<p><a href="'+html.escape(Path(final['report']).as_uri())+'">Read the final report and evidence</a></p>'
 card+='<p class="id">Thread '+html.escape(a['threadId'])+'</p></section>'
 cards.append(card)
audit=['Supporting evidence: iteration_ledger.json contains exact prompts, turn IDs, completion timestamps, coordinator assessments, final answers and report hashes. RESEARCH_PROGRAMME.txt is the complete per-turn index; scope_map.json maps original proposals to owners.',
'Read COORDINATOR_ERRATA.txt alongside the reports. It qualifies rational-versus-real attainment in a secondary reflection game and records a withdrawn carrier-intersection illustration from noise iteration1. The main stochastic frontiers and computed legal-action certificates are unchanged.',
'Process limitations: the old causal thread could not accept a new turn because of an absolute-path execution error; a dedicated successor preserved its paper and reviews. Five first-turn threads attempted forbidden read-only Git status/diff checks, which failed; no mutations appear in the captured command records. Later prompts explicitly prohibited all Git commands. PROCESS_NOTES.txt and history_snapshots retain the details.',
'No work was published. Source-access gaps and limited reading depth are listed in each source inventory. The full Structured Boolean Factorization note was unavailable; its public summary was assessed, and no theorem from the unavailable text is claimed to have been checked.']
txt+=['EVIDENCE AND LIMITATIONS','']+audit
(r/'RESEARCH_SUMMARY.txt').write_text('\n\n'.join(txt),encoding='utf-8')
page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>B-Theory research summary</title><style>body{max-width:1050px;margin:48px auto;padding:0 24px;font:16px/1.6 system-ui;background:#f8fafc;color:#172232}h1{font-size:36px;line-height:1.15}h2{font-size:23px}section{background:white;border:1px solid #d9e1ec;border-radius:12px;padding:18px 24px;margin:22px 0}p{margin:10px 0}.id{font:13px/1.5 monospace;overflow-wrap:anywhere;color:#526275}a{color:#1557a0}</style></head><body><h1>B-Theory research: results and limits</h1><p>4 November 2026</p>'
page+=''.join('<p>'+html.escape(x)+'</p>' for x in intro)+''.join(cards)+'<h2>Evidence and limitations</h2>'+''.join('<p>'+html.escape(x)+'</p>' for x in audit)+'</body></html>'
(r/'RESEARCH_SUMMARY.html').write_text(page,encoding='utf-8')
print(f'Summary created for {len(ass)} assessed final reports; {n}/30 completed turns.')
