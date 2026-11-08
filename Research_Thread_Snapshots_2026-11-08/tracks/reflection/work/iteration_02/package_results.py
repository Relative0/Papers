from pathlib import Path
import hashlib, json, html, re, shutil

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'work'/'iteration_02'; OUT=ROOT/'outputs'/'iteration_02'
before=json.loads((WORK/'iteration01_baseline.json').read_text())
old=ROOT/'outputs'/'iteration_01'
after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in old.iterdir() if p.is_file()}
assert before==after,'iteration_01 changed'
sources=json.loads((WORK/'retrievals.json').read_text())
scopes={
 'decision_regions.pdf':'Section 2: deterministic tests, decision regions, version spaces, expected-cost stopping objective. No approximation-proof audit.',
 'controlled_sensing.html':'Model, common-policy information restriction, sequential-testing results and fixed/asymptotic comparison. No full proof audit.',
 'markov_control_cost.html':'Sections 1,3,5: fixed hypothesis with controlled Markov observations; nonuniform control cost. No asymptotic theorem imported.',
 'change_diagnosis.html':'Sections 2-3: change law, risks, posterior process, optimal stopping reformulation; broader change diagnosis distinguished.',
 'r4.html':'Current manuscript bytes equal the iteration_01 snapshot; timing and compiled-equivalence definitions re-used from section3-4 reading.'}
for s in sources:
 s['reading_scope']=scopes[s['file']]
 s['snapshot_path']=str(WORK/'sources'/s['file'])
(OUT/'sources.json').write_text(json.dumps({'access_date':'2026-11-04','sources':sources,
 'inherited_iteration01':{'directory':str(old),'all_files_unchanged':True,'hashes':before},
 'novelty':'Specific finite results proved; general Bayesian/control/diagnosis ingredients established; priority not claimed.'},indent=2),encoding='utf-8')
for a,b in [('reviewer_report.txt','ai_review.txt'),('review_checks.py','ai_review_checks.py'),('review_checks.json','ai_review_checks.json')]:
 shutil.copyfile(WORK/'reviewer'/a,OUT/b)
txt=(OUT/'report.txt').read_text(encoding='utf-8')
blocks=[]
for chunk in re.split(r'\n\s*\n',txt.strip()):
 lines=chunk.splitlines()
 if len(lines)==1 and (re.match(r'^\d+\. ',chunk) or chunk=='RESULT' or chunk.startswith('SOURCES —')):
  blocks.append('<h2>'+html.escape(chunk)+'</h2>')
 elif any(s.startswith('    ') for s in lines):
  blocks.append('<pre>'+html.escape(chunk)+'</pre>')
 else:
  esc=html.escape(' '.join(s.strip() for s in lines))
  esc=re.sub(r'https://[^\s<]+',lambda m:'<a href="'+m.group()+'">'+m.group()+'</a>',esc)
  blocks.append('<p>'+esc+'</p>')
doc='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Diagnosis before a late mechanism change — iteration 2</title>
<style>body{background:#faf9f5;color:#18332f;font:18px/1.65 Georgia,serif;margin:0}
main{max-width:1000px;padding:42px 28px 80px;margin:auto}h1,h2,nav{font-family:system-ui,sans-serif}
h1{line-height:1.2;font-size:34px}h2{font-size:25px;margin-top:40px;padding-top:24px;border-top:1px solid #cbd7d2}
pre{font:14px/1.6 Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2ed;padding:18px}
a{color:#086c60;overflow-wrap:anywhere}nav{font-size:15px}img{width:100%;height:auto}</style>
<main><h1>Diagnosis before a late mechanism change</h1>
<nav>Iteration 2 · <a href="report.txt">Plain text</a> · <a href="checks.json">Exact checks</a> ·
<a href="sources.json">Sources</a> · <a href="ai_review.txt">Independent AI review</a></nav>
<figure><img src="frontier.png" alt="Two exact normalized cost frontiers showing the benefit of adaptive diagnosis"><figcaption>Exact frontiers for alpha &gt; 0. Formulas and proofs follow.</figcaption></figure>'''+ '\n'.join(blocks)+'</main></html>'
(OUT/'report.html').write_text(doc,encoding='utf-8')
manifest=[{'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
          for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='manifest.json']
(OUT/'manifest.json').write_text(json.dumps({'iteration':2,'status':'complete; awaiting iteration3 choice',
 'iteration01_unchanged':True,'files':manifest},indent=2),encoding='utf-8')
print(json.dumps({'packaged_files':len(manifest),'report_words':len(txt.split()),'iteration01_unchanged':True},indent=2))
