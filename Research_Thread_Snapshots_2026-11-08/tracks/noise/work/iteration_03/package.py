"""Build explanatory files and preservation/manifest evidence; no old writes."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,html,re,zipfile
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE=Path(__file__).resolve().parents[2]
OUT=BASE/'outputs/iteration_03'
cert=json.loads((OUT/'certificates.json').read_text())
NAMES='axyz'
def carrier(c):return '{'+','.join(NAMES[h] for h in range(4) if c>>h&1)+'}'
lines=['COMPLETE EXACT POLICY TREES','State order: a,x,y,z. Labels: 0,1,2,0.','Every indentation is an observed bit; all unspecified actions are shown.','Randomize once over the listed trees with the exact weights. Each HC component','also meets the seed-aware committed remaining-risk constraint.','']
def walk(p,prefix=''):
    if p[0]=='stop':lines.append(prefix+'STOP, report '+str(p[1]));return
    lines.append(prefix+'TEST '+p[1]+' on '+carrier(p[2]))
    for y in (0,1):walk(p[y+3],prefix+str(y)+' | ')
for c in cert:
    if c['mode'] not in ('gate_max','ppr'):continue
    lines+=['',c['label'].upper(),'Value='+c['objective']]
    for i,m in enumerate(c['mixture'],1):
        lines+=['','Tree '+str(i)+', weight='+m['weight']];walk(m['policy'])
(OUT/'policies.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.spines.top':False,'axes.spines.right':False})
fig,(a,b)=plt.subplots(1,2,figsize=(12.8,5.4),gridspec_kw={'width_ratios':[1.2,1]})
fig.patch.set_facecolor('#f7f8fa')
values=[F(cert[i]['objective']) for i in (4,0,2)]
colors=['#7c8795','#126b8c','#c17a16']
a.barh(['Episode only','HC-commit','Specified PPR'],list(map(float,values)),color=colors,height=.55)
a.invert_yaxis();a.set_xlim(0,.535);a.set_xlabel(r'$\max_h\,[e_h + 0.02\,\mathbb{E}_h(T)]$')
for i,v in enumerate(values):a.text(float(v)+.006,i,f'{float(v):.6f}',va='center',fontsize=12)
a.set_title('Exact horizon-five optima',loc='left',fontweight='bold',pad=18)
b.plot([3,4,5],list(map(float,[F(25817,48750),F(84989,202500),values[1]])),marker='o',color=colors[1],lw=2.5,label='HC-commit')
b.plot([3,4,5],list(map(float,[F(25817,48750),F(77,146),values[2]])),marker='o',color=colors[2],lw=2.5,label='Specified PPR')
b.set_xticks([3,4,5]);b.set_ylim(.39,.55);b.set_xlabel('Maximum observations');b.set_ylabel('Optimized composite loss');b.legend(frameon=False,loc='lower left')
b.set_title('PPR screening delay has a cost',loc='left',fontweight='bold',pad=18)
fig.suptitle('Noisy RF admissibility: contracts have different costs',x=.06,ha='left',fontsize=19,fontweight='bold')
fig.text(.06,.025,'Same four-state model; known BSC error 1/5; allowance 1/50. A tailored time-uniform gate attains the HC optimum.',fontsize=10,color='#454d58')
fig.tight_layout(rect=(.025,.08,.99,.91));fig.savefig(OUT/'comparison.png',dpi=160);plt.close(fig)

body=html.escape((OUT/'report.txt').read_text(encoding='utf-8'))
body=re.sub(r'(https://[^\s<]+)',r'<a href="\1">\1</a>',body)
doc='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Noisy admissibility — consolidated report</title><style>body{font-family:system-ui,sans-serif;color:#18242c;background:#f7f8fa;max-width:1060px;margin:40px auto;padding:0 24px}nav{line-height:2}a{color:#126b8c}img{width:100%;height:auto;background:white;border:1px solid #dbe1e5;margin:20px 0}pre{font-family:ui-monospace,Consolas,monospace;font-size:15px;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere;background:white;border:1px solid #dbe1e5;padding:28px}h1{font-size:30px}</style><h1>Noisy admissibility: three-iteration research report</h1><nav><a href="report.txt">Plain text report</a> · <a href="certificates.json">Exact certificates</a> · <a href="policies.txt">Policy trees</a> · <a href="independent_ai_review.txt">Independent review</a> · <a href="video_storyboard.txt">Video explanation/storyboard</a> · <a href="sources.json">Source ledger</a></nav><img src="comparison.png" alt="Episode-only loss 0.367481; HC-commit 0.418284; specified PPR 0.454920. HC and PPR values are also compared at horizons three and four."><pre>'''+body+'</pre></html>'
(OUT/'report.html').write_text(doc,encoding='utf-8')

sources=[
 ('B1','From Observable States to Acquirable Predictive Models','https://www.b-theory.com/manuscripts-html/acquirable-predictive-models/','Section2, Lemma1','inherited iteration01; RF criterion'),
 ('B2','Binary Order-Thinning','https://www.b-theory.com/manuscripts-html/binary-order-thinning/','structural background','inherited iteration01'),
 ('P1','RAO*: An Algorithm for Chance-Constrained POMDPs','https://people.csail.mit.edu/psantana/data/files/articles/2016_AAAI_rao.pdf','Sections2–3, equations10–17','inherited iteration02; survival conditioning'),
 ('P2','A Linear Programming Approach to Sequential Hypothesis Testing','https://arxiv.org/pdf/1501.05870','Section4, Theorems4.1–4.2','inherited iteration02; LP antecedent'),
 ('P3','A Time Consistent Formulation of Risk Constrained Stochastic Optimal Control','https://arxiv.org/pdf/1503.07461','TheoremsII.4–II.5, III.3','inherited iteration02; risk-to-go background'),
 ('P4','Confidence sequences for sampling without replacement','https://papers.nips.cc/paper_files/paper/2020/file/e96c7de8f6390b1e6c71556e4e0a4959-Paper.pdf','Section2.1, Proposition2.1','inherited iterations01–02; prior/posterior-ratio method'),
 ('P5a','Efficient computation of equilibria for extensive two-person games','https://research.ibm.com/publications/efficient-computation-of-equilibria-for-extensive-two-person-games','abstract, authors, 1996 publication record','opened 2026-11-04 iteration03; sequence-form antecedent'),
 ('P5b','Extensive Games and the Sequence Form — Bernhard von Stengel','https://conferences.mpi-inf.mpg.de/adfocs-24/material/Bernhard/2ext-adfocs.pdf','perfect recall, realization probabilities and sequence form','opened 2026-11-04 iteration03; primary author slides'),
 ('P6','Computing with Noisy Information','https://cadmo.ethz.ch/education/lectures/HS18/SAADS/papers/computing_noisy_information.pdf','Section1.1, page1002','inherited iteration01; repeated-majority amplification')]
(OUT/'sources.json').write_text(json.dumps({'access_date':'2026-11-04','coverage':'Targeted primary sources, not systematic novelty review. Earlier consulted contents inherited; no separate novelty task contacted.','failed_access':[{'url':'https://ai.stanford.edu/~koller/Papers/Koller%2Bal%3AGEB96.pdf','status':'timeout; no fresh full reading claimed'}],'sources':[dict(zip(('id','title','url','locator','access_and_use'),s)) for s in sources]},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

prior=json.loads((BASE/'work/iteration_03/prior_hashes.json').read_text(encoding='utf-8-sig'))
bad=[]
for item in prior:
    p=Path(item['path'])
    if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest().lower()!=item['sha256'].lower():bad.append(str(p))
prior_paths={str(Path(i['path'])) for i in prior}
actual={str(p) for d in ('outputs/iteration_01','outputs/iteration_02','work/iteration_01','work/iteration_02') for p in (BASE/d).rglob('*') if p.is_file()}
added=sorted(actual-prior_paths)
pres={'status':'PASS' if not bad and not added else 'FAIL','prior_files_checked':len(prior),'changed_or_missing':bad,'new_files_in_prior_directories':added,'method':'SHA256 for every file in both prior work and output trees, snapshot before iteration03 edits; no Git commands used.'}
(OUT/'preservation_check.json').write_text(json.dumps(pres,indent=2)+'\n')
assert pres['status']=='PASS',pres
manifest={'iteration':3,'planned_iterations':3,'status':'complete','date':'2026-11-04','scope':'N5 exact optimization; N6 only bounded exact immediate-cap feasibility check; no fourth iteration','video':'Written explanation/storyboard per final scope steering; no rendered video or audio','authorization':'New files only in work/iteration_03 and outputs/iteration_03. No Git, external writes, publication, paid API, GPU, credentials or security changes.','verification':{'new_exact_certificates':5,'fresh_independent_checker':'PASS','realization_LP':'599 variables,171 flows,85 full HC rows','prior_files_preserved':len(prior),'earlier_erratum':'Invalid q/xyz intersection example explicitly withdrawn; code and values unaffected.'},'files':[]}
for p in sorted(OUT.iterdir()):
    if p.is_file() and p.name not in ('manifest.json','research_bundle.zip'):
        data=p.read_bytes();manifest['files'].append({'name':p.name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(OUT/'research_bundle.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for iteration in (1,2,3):
        for p in sorted((BASE/f'outputs/iteration_{iteration:02}').rglob('*')):
            if p.is_file() and p.name!='research_bundle.zip':z.write(p,p.relative_to(BASE/'outputs'))
print(json.dumps({'preservation':pres,'current_deliverables':len(manifest['files'])+2,'bundle_bytes':(OUT/'research_bundle.zip').stat().st_size,'report_words':len((OUT/'report.txt').read_text(encoding='utf-8').split()),'PPR_relative_loss':float((values[2]-values[1])/values[1])},indent=2))
