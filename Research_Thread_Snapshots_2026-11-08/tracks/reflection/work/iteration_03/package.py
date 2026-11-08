from pathlib import Path
import json,hashlib,html,re,shutil
root=Path(__file__).resolve().parents[2]; out=root/'outputs'/'iteration_03'; work=root/'work'/'iteration_03'
base=json.loads((work/'preserved.json').read_text())
assert all(hashlib.sha256((root/p).read_bytes()).hexdigest()==h for p,h in base.items())
originals=json.loads((root/'outputs/iteration_01/sources.json').read_text())['inherited_inputs']
assert all(hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'] for f in originals)
for src,dst in [('review.txt','ai_review.txt'),('checks.py','ai_review_checks.py'),('checks.json','ai_review_checks.json')]:
 shutil.copyfile(work/'reviewer'/src,out/dst)
txt=(out/'report.txt').read_text(encoding='utf-8')
parts=[]
for chunk in re.split(r'\n\s*\n',txt.strip()):
 lines=chunk.splitlines()
 if len(lines)==1 and (re.match(r'^\d+\. ',chunk) or chunk=='FINAL RESULT' or chunk.startswith('PRIMARY REFERENCES')):
  parts.append('<h2>'+html.escape(chunk)+'</h2>')
 elif any(line.startswith(' ') for line in lines):parts.append('<pre>'+html.escape(chunk)+'</pre>')
 else:
  s=html.escape(' '.join(lines))
  s=re.sub(r'https://[^\s<]+',lambda m:'<a href="'+m.group()+'">'+m.group()+'</a>',s)
  parts.append('<p>'+s+'</p>')
doc='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Typed self-prediction — final research report</title><style>
body{margin:0;background:#faf9f4;color:#19372e;font:18px/1.65 Georgia,serif}main{max-width:1000px;margin:auto;padding:45px 28px 80px}
h1,h2,nav{font-family:system-ui,sans-serif}h1{line-height:1.2}h2{border-top:1px solid #ccd8d0;padding-top:24px;margin-top:40px;font-size:25px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.6 Consolas,monospace;background:#edf2ec;padding:18px}
a{color:#076d5e;overflow-wrap:anywhere}nav{font-size:15px}</style><main><h1>Typed self-prediction under disclosure and mechanism change</h1>
<nav>Final report · 4 November 2026 · <a href="report.txt">Plain text</a> · <a href="summary.json">Verified summary</a> ·
<a href="checks.json">Exact checks</a> · <a href="ai_review.txt">Fresh AI review</a></nav>'''+ '\n'.join(parts)+'</main></html>'
(out/'report.html').write_text(doc,encoding='utf-8')
checks=json.loads((out/'checks.json').read_text())
review=json.loads((out/'ai_review_checks.json').read_text())
summary={'status':'all three authorized research turns complete','date':'2026-11-04','timezone':'Asia/Bangkok',
 'new_result':{'risk':checks['formula'],'domain':checks['parameter_domain'],
 'positive_region':'c < [3(1-lambda)-(22-6lambda)h]/44','proof':'Analytic branch dominance and exhaustive five stopping-tree reduction; grids corroborate.',
 'example':checks['example'],'mandatory_example':checks['forced_two_example']},
 'prior_contracts':{'iteration_01':'Frozen mechanism, common-fixed-point exactness and separate leakage game.',
 'iteration_02':'Exactly one stopping-count-independent late shock, attenuation and cost frontiers.'},
 'checks':{'parent':checks['status'],'review':review,'prior_files_preserved':len(base),'original_inputs_preserved':len(originals)},
 'review_status':'Independent AI mathematical pass; not external peer review or novelty certification.',
 'primary_sources':[{'url':u,'access_date':'2026-11-04'} for u in ['https://arxiv.org/html/1310.1844','https://arxiv.org/html/0710.4847','https://proceedings.mlr.press/v33/javdani14.pdf','https://www.b-theory.com/manuscripts-html/reflective-self-models/']],
 'prior_source_inventories':[str(root/'outputs/iteration_01/sources.json'),str(root/'outputs/iteration_02/sources.json')],
 'deliverable_paths':[str(out/n) for n in ['report.txt','report.html','checks.py','checks.json','ai_review.txt','ai_review_checks.py','ai_review_checks.json','summary.json','manifest.json']],
 'further_iteration_authorized':False}
(out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
manifest=[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in sorted(out.iterdir()) if p.is_file() and p.name!='manifest.json']
(out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps({'packaged_files':len(manifest),'words':len(txt.split()),'prior_files_unchanged':len(base),'original_inputs_unchanged':len(originals)},indent=2))
