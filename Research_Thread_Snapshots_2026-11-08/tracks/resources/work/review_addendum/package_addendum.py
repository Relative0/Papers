from pathlib import Path
from html import escape
from html.parser import HTMLParser
import hashlib,json,re,subprocess,sys

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs/review_addendum'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(name,value):(OUT/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')

run=subprocess.run([sys.executable,'-B',str(OUT/'check_addendum.py')],capture_output=True,text=True,check=True)
result=json.loads(run.stdout)
assert result['status']=='passed'
dump('check-results.json',result)

originals=json.loads((ROOT/'work/review_addendum/prior-hashes.json').read_text(encoding='utf-8-sig'))
for row in originals:
    row['sha256_after']=digest(Path(row['path']))
    row['unchanged']=row['sha256_after']==row['sha256']
    assert row['unchanged'],row['path']
dump('preservation.json',{'date':'2026-11-08','prior_files':originals,'all_unchanged':True})

text=(OUT/'addendum.txt').read_text(encoding='utf-8')
blocks=re.split(r'\n\n+',text.strip())
body=[]
for block in blocks[1:]:
    if re.match(r'^\d\. [A-Z]',block) and '\n' not in block:
        body.append('<h2>'+escape(block.title())+'</h2>')
    elif 'Report row        Alternative' in block:
        body.append('<div class="scroll"><pre>'+escape(block)+'</pre></div>')
    else:body.append('<p>'+escape(block)+'</p>')
html='''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Substantive review addendum — resource-limited self-models</title>
<style>
body{margin:0;background:#f3f5f5;color:#182c38;font:17px/1.65 system-ui,Segoe UI,sans-serif}
main{max-width:920px;margin:auto;padding:2.5rem clamp(1.2rem,4vw,3rem);background:white}
h1{font-size:2rem;line-height:1.2;margin:.6rem 0}h2{font-size:1.25rem;color:#00635e;margin:2rem 0 .8rem}
p{white-space:pre-line;overflow-wrap:anywhere}.meta{color:#536570;font-size:.9rem}
a{color:#00635e;text-underline-offset:3px}nav{display:flex;gap:1.2rem;flex-wrap:wrap;margin:1.5rem 0}
.scroll{overflow-x:auto;background:#eef5f4;padding:1rem}pre{font:13px/1.7 Consolas,monospace;margin:0}
@media print{body{background:white}main{max-width:none;padding:0}nav{display:none}h2{break-after:avoid}p{orphans:3;widows:3}pre{font-size:10px}}
</style></head><body><main>
<div class="meta">Resource-limited self-models · 8 November 2026 · Review addendum</div>
<h1>Allocation and robustness: two clarifications</h1>
<nav aria-label="Related files"><a href="../iteration_03/report.html">Original report</a><a href="addendum.txt">Plain text</a><a href="check_addendum.py">Reproducible checker</a><a href="check-results.json">Exact results</a></nav>
'''+''.join(body)+'</main></body></html>'
(OUT/'addendum.html').write_text(html,encoding='utf-8')
class Check(HTMLParser):
    def __init__(self):super().__init__();self.headings=0;self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=='h2':self.headings+=1
        if tag=='a':self.links.append(dict(attrs)['href'])
parser=Check();parser.feed(html)
assert parser.headings==3
for ref in parser.links:assert (OUT/ref).is_file()
entries=[{'file':p.name,'bytes':p.stat().st_size,'sha256':digest(p)}
         for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='manifest.json']
dump('manifest.json',{'date':'2026-11-08','files':entries,'omits':'This manifest itself.'})
for row in entries:assert digest(OUT/row['file'])==row['sha256']
print(json.dumps({'status':'passed','prior_files_preserved':len(originals),
                 'deliverables_hashed':len(entries),'html_links_checked':len(parser.links),
                 'weighted_ROM_checks':result['robustness']['weighted_transition_checks']}))
