"""Plot the proved normalized frontiers, alpha>0; no fitted data."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

out=Path(__file__).parent
x=np.linspace(0,.23,1001)
fig,axes=plt.subplots(1,2,figsize=(11,4.8),sharey=True)
for ax in axes:
    ax.set_facecolor('#f8faf8')
    ax.set_xlim(0,.23); ax.set_ylim(-.012,.235)
    ax.grid(alpha=.2); ax.set_xlabel('Probe cost / alpha')
    ax.axhline(0,color='#777777',linewidth=.8)
axes[0].set_ylabel('Optimal net risk improvement / alpha')
axes[0].plot(x,3/32-11*x/8,'--',color='#888888',label='Adaptive second probe')
axes[0].plot(x,-x,':',color='#b16438',label='One probe')
axes[0].plot(x,np.maximum(0,3/32-11*x/8),color='#166b5e',linewidth=3,label='Exact optimum')
axes[0].axvline(3/44,color='#166b5e',linewidth=1,alpha=.5)
axes[0].annotate('3/44',xy=(3/44,.008),xytext=(3/44+.008,.038),arrowprops={'arrowstyle':'-','color':'#555'})
axes[0].set_title('Probe error = 1/4\nOne probe has zero immediate decision value')
axes[1].plot(x,3/16-x,'--',color='#b16438',label='One probe')
axes[1].plot(x,111/512-41*x/32,'--',color='#888888',label='Adaptive second probe')
axes[1].plot(x,np.maximum.reduce([np.zeros_like(x),3/16-x,111/512-41*x/32]),color='#166b5e',linewidth=3,label='Exact optimum')
for cut,label,height in [(5/48,'5/48',.12),(3/16,'3/16',.035)]:
    axes[1].axvline(cut,color='#166b5e',linewidth=1,alpha=.5)
    axes[1].text(cut,height,label,ha='center',va='bottom',fontsize=9,
                 bbox={'facecolor':'#f8faf8','edgecolor':'none','alpha':.9})
axes[1].set_title('Probe error = 1/16\nAdaptive, then one probe, then no probe')
for ax in axes: ax.legend(loc='upper right',fontsize=8)
fig.suptitle('Late-shock diagnosis: exact cost frontiers',fontsize=15)
fig.text(.5,.015,'alpha = (1 - reveal probability) × |1 - 2 × shock probability|; prior fault probability = 1/4',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.055,1,.94))
fig.savefig(out/'frontier.png',dpi=170)
fig.savefig(out/'frontier.svg')
plt.close(fig)
print('Saved frontier.png and frontier.svg')
