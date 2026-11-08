"""Exact finite-model companion figures; no simulated apparatus data."""
from pathlib import Path
from fractions import Fraction as F
import os,json,hashlib
R=Path(__file__).resolve().parents[1]
cache=R/'tmp/mpl';cache.mkdir(parents=True,exist_ok=True)
os.environ['MPLCONFIGDIR']=str(cache)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
out=R/'paper/figures';out.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
t=np.linspace(0,1,201);d=np.array([64,4,-64,-64]);colors=['#136f63','#3265a8','#9a5a14','#993b57'];styles=['-','--','-.',':']
fig,axes=plt.subplots(1,2,figsize=(10.8,4.2),sharey=True)
for ax,base,name in zip(axes,[(96,96,145,241),(100,160,129,129)],['Segment S1','Segment S2']):
    risks=(np.array(base)[:,None]+d[:,None]*t)/625
    for i,h in enumerate(['011','100','110','111']):ax.plot(t,risks[i],color=colors[i],ls=styles[i],lw=2.2,label='Origin '+h)
    ax.axhline(float(F(6353,30625)),color='#444444',ls=(0,(3,3)),lw=1.2,label='Full minimax value')
    ax.set(title=name,xlabel='Terminal-report parameter t',xlim=(0,1),ylim=(.08,.40));ax.grid(alpha=.18)
axes[0].set_ylabel('Probability of wrong original label')
handles,labels=axes[0].get_legend_handles_labels();fig.legend(handles,labels,loc='lower center',ncol=5,fontsize=9)
fig.suptitle('Two nontrivial reporting segments on the least-favourable-prior optimal subset',fontsize=12)
fig.tight_layout(rect=(0,.11,1,.94))
for ext in ('png','svg'):fig.savefig(out/f'optimal-reporting-segments.{ext}',dpi=180,metadata={'Date':None} if ext=='svg' else {})
plt.close(fig)
fig,ax=plt.subplots(figsize=(8.8,4.2))
values=[F(69,32),F(55,24)]
bars=ax.bar([0,1],list(map(float,values)),color=['#61786b','#136f63'],width=.52)
ax.set_xticks([0,1],['Uniform-average error ≤ 1/4','Every origin error ≤ 1/4'])
ax.set(ylabel='Minimum uniform expected reads',ylim=(0,2.8),title='Same hard cap four, different report-error guarantees')
for b,v in zip(bars,values):ax.text(b.get_x()+b.get_width()/2,float(v)+.06,f'{v} ≈ {float(v):.4f}',ha='center')
ax.text(.5,2.60,'Additional expected reads: 13/96 ≈ 0.1354',ha='center',weight='bold')
ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
fig.text(.5,.025,'Exact stipulated model; all three resets add 3 to each total unit cost. No device measurements.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.07,1,1))
for ext in ('png','svg'):fig.savefig(out/f'statewise-guarantee-read-cost.{ext}',dpi=180,metadata={'Date':None} if ext=='svg' else {})
plt.close(fig)
manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()}
(R/'verification/art-hashes.json').write_text(json.dumps(dict(status='generated; visual/source review pending',files=manifest,scope='Exact model figures; two nontrivial optimal-face segments only, not entire restricted risk set; constrained-cost comparison changes error guarantee.'),indent=2)+'\n')
print('Generated4PNG/SVGartifacts; no physical or empirical data')
