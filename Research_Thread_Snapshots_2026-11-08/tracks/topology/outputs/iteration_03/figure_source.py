from pathlib import Path
import json, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs'/'iteration_03'
d=json.loads((OUT/'checks.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none'})
fig,axs=plt.subplots(1,2,figsize=(15,7.5),gridspec_kw={'wspace':0.15})
fig.patch.set_facecolor('#f6f8fb')
fig.suptitle('Two bits realize a rootless unbalanced cycle',fontsize=22,fontweight='bold',y=.95,color='#13263c')
fig.text(.5,.885,'Nine states  •  Height two  •  No triangle loses all three edges',ha='center',fontsize=13,color='#4c5d70')
ax=axs[0]
pos={0:(.8,0),1:(3.0,0),2:(0,1.2),3:(1.3,1.2),4:(2.6,1.2),5:(3.9,1.2),6:(.4,2.4),7:(1.95,2.4),8:(3.5,2.4)}
kept=set(map(tuple,d['retained_comparabilities']))
for x,y in d['covers']:
    a,b=pos[x],pos[y]
    color='#256b9b' if (x,y) in kept else '#bb6449'
    ax.plot([a[0],b[0]],[a[1],b[1]],color=color,lw=1.8,zorder=1,alpha=.7)
for i,(x,y) in pos.items():
    ax.scatter([x],[y],s=1500,c='white',edgecolors='#243e59',linewidths=1.5,zorder=2)
    label=''.join(map(str,d['labels_bits'][i]))
    ax.text(x,y,f'{i}\n{label}',ha='center',va='center',fontsize=12,fontweight='bold',zorder=3,linespacing=1.2)
ax.text(1.95,3.02,'P: states and Boolean labels',ha='center',fontsize=15,fontweight='bold',color='#13263c')
ax.text(1.95,-.55,'Higher in the picture = higher in the order\nLines are covers; take their transitive closure.',ha='center',fontsize=10.5,color='#4c5d70')
ax.legend(handles=[Line2D([0],[0],color='#256b9b',lw=2,label='Retained cover'),Line2D([0],[0],color='#bb6449',lw=2,label='Deleted cover')],loc='lower center',bbox_to_anchor=(.5,-.12),ncol=2,frameon=False,fontsize=10)
ax.set_xlim(-.5,4.4);ax.set_ylim(-.75,3.3);ax.axis('off')

ax=axs[1];cycle=d['signed_cycle'];angles=[math.pi/2-2*math.pi*i/9 for i in range(9)]
pts=[(1.4*math.cos(a),1.4*math.sin(a)) for a in angles]
for j,(x,y) in enumerate(pts):
    nx,ny=pts[(j+1)%9];sgn=cycle['signs'][j]
    color='#c16b13' if sgn<0 else '#6d8094'
    ax.plot([x,nx],[y,ny],color=color,lw=3 if sgn<0 else 1.8,ls='--' if sgn<0 else '-',zorder=1)
    a=angles[j]-math.pi/9
    label=''.join(map(str,cycle['columns'][j]))+('  −' if sgn<0 else '  +')
    ax.text(1.01*math.cos(a),1.01*math.sin(a),label,ha='center',va='center',fontsize=10,color=color,fontweight='bold' if sgn<0 else 'normal',bbox={'facecolor':'#f6f8fb','edgecolor':'none','pad':1.5})
    ax.scatter([x],[y],s=760,c='white',edgecolors='#243e59',linewidths=1.5,zorder=2)
    ax.text(x,y,''.join(map(str,cycle['rows'][j])),ha='center',va='center',fontsize=11,fontweight='bold',zorder=3)
ax.text(0,1.98,'Relative signed-incidence graph',ha='center',fontsize=15,fontweight='bold',color='#13263c')
ax.text(0,0,'Rootless\nUnbalanced',ha='center',va='center',fontsize=12,fontweight='bold',color='#243e59')
ax.text(0,-1.95,'Circles = deleted comparisons\nConnections = deleted triangles; + / − are signed-graph signs',ha='center',fontsize=10.5,color='#4c5d70')
ax.set_xlim(-2,2);ax.set_ylim(-2.25,2.26);ax.set_aspect('equal');ax.axis('off')
fig.subplots_adjust(top=.83,bottom=.2,left=.04,right=.97)
fig.text(.5,.09,r'$H_1(K,L;\mathbb{Z})=\mathbb{Z}/2$     •     $H_2(K,L;\mathbb{Z})=0$     •     $H_1(L)\to H_1(K):\ \times 2$',ha='center',fontsize=16,color='#13263c')
fig.text(.5,.035,'Full relative Smith form: diag(1,1,1,1,1,1,1,1,2).  Odd-field acyclicity does not certify a homotopy equivalence.',ha='center',fontsize=11,color='#4c5d70')
for ext in ('png','svg'):
    fig.savefig(OUT/f'witness_figure.{ext}',dpi=180,facecolor=fig.get_facecolor())
print('witness_figure.png and .svg written')
