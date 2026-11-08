from pathlib import Path
from fractions import Fraction as F
import json,hashlib
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs/iteration_02'
def read(n):return json.loads((OUT/n).read_text())
def short(p):
    if p[0]=='stop':return 'L'+str(p[1])
    _,e,c,a,b=p
    carrier=''.join('axyz'[h] for h in range(4) if c>>h&1)
    return f'{e}[{carrier}](0:{short(a)},1:{short(b)})'
lines=['CERTIFIED OPTIMAL POLICIES -- iteration 02','L0,L1,L2 denote terminal target reports. Test notation shows carrier and both branches.','Each mixture is selected once with the listed exact probabilities. State rows are (certificate risk, target error, expected samples), in a,x,y,z order.','']
for r in read('contract_comparison.json'):
    lines.append(f"N={r['horizon']} objective={r['objective_type']} risk={r['risk_type']} mode={r['mode']} value={r['objective']}")
    lines.append('State metrics: '+repr(r['state_metrics']))
    for i,m in enumerate(r['mixture']):lines.append(f"  {i+1}. weight {m['weight']}: {short(m['policy'])}")
    lines.append('')
(OUT/'policies.txt').write_text('\n'.join(lines)+'\n')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axes=plt.subplots(1,2,figsize=(11.8,4.3))
for ax,file,xlabel,ylabel,limit in [(axes[0],'risk_curve_n3.json','Per-state episode risk cap delta','Optimal max-state (error + 0.02 × samples)',(0,.20)),(axes[1],'cost_curve_n3.json','Uniform target-error cap eta','Minimum worst-state expected samples',(.41,.67))]:
    d=read(file);xx=[];yy=[]
    for s in d['segments']:
        for x in (F(s['left']),F(s['right'])):xx.append(float(x));yy.append(float(F(s['intercept'])+F(s['slope'])*x))
    ax.plot(xx,yy,'o-',color='#146b65',lw=2,ms=4)
    ax.set(xlabel=xlabel,ylabel=ylabel,xlim=limit)
    ax.grid(alpha=.2);ax.spines[['top','right']].set_visible(False)
axes[0].set_title('Three-sample exact minimax frontier')
axes[1].set_title('Three-sample cost frontier at delta = 0.02')
fig.tight_layout();fig.savefig(OUT/'frontiers.png',dpi=170);plt.close(fig)
# Verify inherited iteration 01 artifacts against its own saved manifest.
prior=ROOT/'outputs/iteration_01/provenance.json'
manifest=json.loads(prior.read_text())
preserved=[]
for r in manifest['deliverables']:
    p=Path(r['path']);actual=hashlib.sha256(p.read_bytes()).hexdigest()
    assert actual==r['sha256'],str(p)
    preserved.append({'path':str(p),'sha256':actual,'matches_iteration_01_manifest':True})
(OUT/'preservation_check.json').write_text(json.dumps(preserved,indent=2)+'\n')
print('Policy catalog, plot and preservation checks complete.')
