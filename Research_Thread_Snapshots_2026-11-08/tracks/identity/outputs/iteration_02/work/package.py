from pathlib import Path
from html.parser import HTMLParser
import html,re,hashlib,json,zipfile,ast

out=Path(__file__).resolve().parents[1]
text=(out/'report.txt').read_text(encoding='utf-8')
parts=re.split(r'\n\s*\n',text.strip())
body=[]
for i,p in enumerate(parts):
    if i==0:continue
    escaped=html.escape(p)
    escaped=re.sub(r'https://[^\s<>]+',lambda m:'<a href="'+m.group(0)+'">'+m.group(0)+'</a>',escaped)
    if '\n' not in p and (re.match(r'\d+\. ',p) or p=='RESULT'):
        body.append('<h2>'+escaped+'</h2>')
    elif any(line.startswith('    ') for line in p.splitlines()):
        body.append('<pre>'+escaped+'</pre>')
    else:body.append('<p>'+escaped.replace('\n',' ')+'</p>')
page='''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Memory under mechanism-respecting replacements — iteration 02</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#fffefa;color:#163e38;font:18px/1.65 Georgia,Cambria,serif}
main{max-width:1000px;margin:auto;padding:52px 40px 90px}h1,h2,nav,.meta{font-family:system-ui,"Segoe UI",sans-serif}
h1{font-size:40px;line-height:1.15}h2{font-size:22px;line-height:1.4;border-top:1px solid #ccdcd5;padding-top:25px;margin-top:40px}
.meta{font-size:14px;color:#567269}p{margin:17px 0}a{color:#176a5c;overflow-wrap:anywhere}
nav,pre{background:#edf5ef;padding:16px 20px}nav{font-size:14px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.6 Consolas,monospace;border-left:3px solid #91b4a7}
@media(max-width:650px){main{padding:24px 18px}h1{font-size:30px}pre{font-size:12px}}
@media print{body{font-size:11pt}main{padding:0}h1{font-size:24pt}nav{display:none}h2{break-after:avoid}}
</style><main><p class="meta">B-Theory · Iteration 02 of 03 · 4 November 2026</p>
<h1>Memory under mechanism-respecting replacements</h1>
<nav><a href="report.txt">Plain text</a> · <a href="checks/results.json">Exact results</a> ·
<a href="checks/exact_checks.py">Main checker</a> · <a href="reviews/independent_review.txt">AI review</a> ·
<a href="sources/sources.json">Primary sources</a></nav>'''+ '\n'.join(body)+'</main></html>'
(out/'report.html').write_text(page,encoding='utf-8')
(out/'README.txt').write_text('''B-THEORY IDENTITY — ITERATION 02 (2026-11-04)
Read report.html or report.txt. This package completes iteration 2 only.

Main result: robust same-register memory is a permutation quotient of End(A).
The finest quotient is constructed from one minimum-rank idempotent and full
endomorphism-congruence closure. General proofs, minimal cases, self-report
counterexamples, primary-source comparison, and an observer-access boundary
are included. General semigroup novelty is not claimed.

Reproduce using Python 3.10+ and standard library (no network/GPU):
  python checks/exact_checks.py
  python reviews/reviewer_checks.py
Each writes its own JSON results beside its script. The main run also compares
three iteration-1 artifact hashes when those inherited paths are available.
If rerunning, elapsed-time fields can change the manifest checksum; the retained
manifest records the delivered run. The bundle contains the original results.

Main exact coverage: 10,228 labeled machines; 91,844 memory-partition cases.
Independent AI review: 206 generated monoids, 1,030 monoid/partition cases,
234 unary machines and 1,114 machine/partition cases. All passed.

Source registry: sources/sources.json. AI review is not external peer review.
All current-turn writes are under outputs/iteration_02; prior iterations were
preserved. No Git commands were run. No publication/upload occurred.

Next proposed question: minimal trusted replacement records when possible
pre-change quotient states are restricted. Await coordinator's iteration-3 prompt.
''',encoding='utf-8')
class CheckHTML(HTMLParser):
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            for k,v in attrs:
                if k=='href' and not v.startswith('https://'):assert (out/v).is_file(),v
CheckHTML().feed(page)
for rel in ('checks/exact_checks.py','reviews/reviewer_checks.py'):
    ast.parse((out/rel).read_text(encoding='utf-8'))
files=sorted(p for p in out.rglob('*') if p.is_file() and 'work' not in p.relative_to(out).parts
             and p.name not in ('MANIFEST-SHA256.txt','research-bundle.zip'))
manifest='\n'.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(out).as_posix() for p in files)+'\n'
(out/'MANIFEST-SHA256.txt').write_text(manifest,encoding='utf-8')
with zipfile.ZipFile(out/'research-bundle.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in files+[out/'MANIFEST-SHA256.txt']:z.write(p,'iteration_02/'+p.relative_to(out).as_posix())
with zipfile.ZipFile(out/'research-bundle.zip') as z:assert z.testzip() is None
for line in manifest.splitlines():
    digest,rel=line.split('  ',1);assert hashlib.sha256((out/rel).read_bytes()).hexdigest()==digest
result=json.loads((out/'checks/results.json').read_text(encoding='utf-8'))
assert result['status']=='PASS' and all(v.get('unchanged') for v in result['inherited_integrity'])
print(json.dumps({'report_words':len(text.split()),'package_files':len(files)+1,
                  'checks':result['status'],'main_cases':result['exhaustive']['totals'],
                  'html_links':'PASS','manifest':'PASS','archive':'PASS',
                  'tracked_inherited_artifacts':'3 unchanged'},indent=2))
