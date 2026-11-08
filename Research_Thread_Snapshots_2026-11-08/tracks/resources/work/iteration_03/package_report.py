from pathlib import Path
from html import escape
from html.parser import HTMLParser
import hashlib,json,re

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs'/'iteration_03'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,obj):(OUT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

prior=json.loads((ROOT/'work/iteration_03/prior-hashes.json').read_text(encoding='utf-8-sig'))
old=json.loads((ROOT/'outputs/iteration_02/provenance.json').read_text(encoding='utf-8'))
seen={r['path'] for r in prior}
for row in old['preserved_inputs']:
    if row['path'] not in seen:
        prior.append({'path':row['path'],'sha256':row['sha256_after']})
checked=[]
for row in prior:
    after=digest(Path(row['path']))
    assert after==row['sha256'],row['path']
    checked.append({**row,'sha256_after':after,'unchanged':True})
dump('provenance.json',{'iteration':3,'date':'2026-11-04','timezone':'Asia/Bangkok',
    'preserved_inputs':checked,'checked_count':len(checked),'all_unchanged':True,
    'scope':'All 22 prior output files compared with iteration-3 start snapshot; four inherited source inputs compared with earlier preservation ledger.',
    'writes':'Only work/iteration_03 and outputs/iteration_03 in this iteration.',
    'git_commands_used':False,'external_publication_or_messages':False,
    'limitations':'No claim of file-system-wide surveillance; preservation claims cover the explicit hashed inputs.'})

sources=[]
for iteration in (1,2):
    path=ROOT/f'outputs/iteration_{iteration:02d}/acquisition-ledger.json'
    entries=json.loads(path.read_text(encoding='utf-8'))
    if isinstance(entries,dict):
        # Preserve the original ledger verbatim as a nested record if its
        # schema differs; do not infer source reading depth from URL alone.
        sources.append({'origin':str(path),'ledger':entries})
    else:
        sources.extend({'origin_iteration':iteration,**entry} for entry in entries)
sources.append({'origin_iteration':3,'name':'golovin2010','url':'https://arxiv.org/abs/1010.3091',
    'access_date':'2026-11-04','reading_depth':'Primary abstract and metadata opened with web tool; no full-paper proof audit.',
    'local_raw_file':None,'sha256':None,'role':'Established adaptive noisy-test antecedent; our fixed schedule has no adaptive competitiveness claim.'})
dump('acquisition-ledger.json',{'date':'2026-11-04','sources':sources,
    'reuse_note':'Earlier raw sources and reading depths retained, not all freshly reread in iteration3.'})

text=(OUT/'report.txt').read_text(encoding='utf-8')
blocks=re.split(r'\n\n+',text.strip())
head=blocks.pop(0)
body=[];nav=[];heading=0
for block in blocks:
    if '\n' not in block and (block=='RESULT' or re.match(r'^\d+\. ',block)):
        heading+=1;ident=f'section-{heading}'
        nav.append(f'<a href="#{ident}">{escape(block.title())}</a>')
        body.append(f'<h2 id="{ident}">{escape(block.title())}</h2>')
    else:
        escaped=escape(block)
        escaped=re.sub(r'https://[^\s<>]+',lambda m:f'<a href="{m.group(0)}">{m.group(0)}</a>',escaped)
        if re.search(r'(?m)^ r  total',block):
            body.append('<pre class="table">'+escaped+'</pre>')
        else:body.append('<p>'+escaped+'</p>')
html='''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Resource-limited self-models — final research report</title>
<style>
:root{color-scheme:light;--ink:#162634;--muted:#52616b;--accent:#006a66}
*{box-sizing:border-box}body{margin:0;background:#f3f5f5;color:var(--ink);font:17px/1.65 system-ui,-apple-system,Segoe UI,sans-serif}
header{background:#142f3b;color:#fff;padding:3.2rem max(1.5rem,calc((100vw - 1000px)/2)) 2.5rem}
.kicker{text-transform:uppercase;letter-spacing:.14em;font-size:.75rem;color:#b2d9d5}
h1{font-size:clamp(2rem,4vw,3.1rem);line-height:1.15;max-width:850px;margin:.5rem 0 1rem}
header p{color:#d5e2e6;margin:.5rem 0;max-width:75ch}.cards{display:flex;gap:1rem;flex-wrap:wrap;margin-top:1.8rem}
.card{border:1px solid #66828c;padding:1rem 1.4rem;min-width:220px;border-radius:8px}.card strong{display:block;font-size:1.8rem;color:#a5eee0}.card span{font-size:.85rem}
main{max-width:1000px;margin:auto;background:white;padding:2rem clamp(1.3rem,4vw,3rem) 4rem}
nav{display:grid;gap:.3rem;border-bottom:1px solid #d4dfdf;padding-bottom:1.5rem;margin-bottom:2rem}nav a{font-size:.9rem}
h2{font-size:1.45rem;line-height:1.3;margin:2.8rem 0 1rem;color:#064e50;scroll-margin-top:1rem}
p{white-space:pre-line;margin:1rem 0;overflow-wrap:anywhere}a{color:var(--accent);text-decoration-thickness:1px;text-underline-offset:3px}
.table{overflow-x:auto;background:#edf5f4;border:1px solid #d4e2e0;padding:1rem;font:13px/1.7 Consolas,monospace}
.downloads{display:flex;gap:1.3rem;flex-wrap:wrap;margin-bottom:1.5rem}.note{color:var(--muted);font-size:.9rem}
@media print{body,main{background:white}header{background:white;color:black;padding:0}header p,.kicker{color:black}nav,.downloads{display:none}.cards{display:none}main{max-width:none;padding:0}h2{break-after:avoid}p{orphans:3;widows:3}a{color:inherit}.table{font-size:9px}}
</style></head><body>
<header><div class="kicker">Research development · iteration 3 of 3 · 4 November 2026</div>
<h1>Learning a rule, then testing where it breaks</h1>
<p>Resource-limited self-models: exact finite risks, learned baselines, cross-context audits, and an equal compiled comparator.</p>
<div class="cards"><div class="card"><strong>10.4%</strong><span>Final response error · 24 total samples</span></div>
<div class="card"><strong>18.6368%</strong><span>Per-interaction diagnosis error</span></div>
<div class="card"><strong>384 / 96</strong><span>Peak states: joint report / prediction only</span></div></div></header>
<main><div class="downloads"><a href="report.txt">Plain text report</a><a href="README.txt">Replication instructions</a><a href="exact-results.json">Exact results</a><a href="ai-review.txt">Skeptical review</a></div>
<p class="note">Conditional finite-model results, not a claim about consciousness or unrestricted generalization. All three iterations are consolidated below. The video section is a storyboard; no rendered video is included.</p>
<nav aria-label="Report contents">'''+''.join(nav)+'</nav>'+''.join(body)+'</main></body></html>'
(OUT/'report.html').write_text(html,encoding='utf-8')
class Audit(HTMLParser):
    def __init__(self):super().__init__();self.ids=set();self.refs=[];self.text=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])
        if tag=='a':self.refs.append(a['href'])
    def handle_data(self,data):self.text.append(data)
parser=Audit();parser.feed(html)
assert heading==11
for ref in parser.refs:
    if ref.startswith('#'):assert ref[1:] in parser.ids
    elif not ref.startswith('https://'):assert (OUT/ref).is_file()
joined=''.join(parser.text)
assert all(line in joined for line in ('.186368','1/24','181,505'))
manifest=[{'file':p.name,'bytes':p.stat().st_size,'sha256':digest(p)}
          for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='deliverable-manifest.json']
dump('deliverable-manifest.json',{'iteration':3,'files':manifest,'omits':'This manifest itself to avoid self-hash recursion.'})
print(json.dumps({'status':'passed','preserved_inputs':len(checked),'html_sections':heading,
    'html_links_checked':len(parser.refs),'manifest_files':len(manifest),'report_words':len(text.split())}))
