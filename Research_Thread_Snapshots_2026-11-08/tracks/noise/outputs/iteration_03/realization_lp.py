"""Full public-history realization LP after necessary local-risk pruning.

All 19 legal carriers are considered at EVERY node; only provably impossible
immediate exclusions are pruned for HC. Full descendant HC-commit rows remain.
Floating-point solution is a cross-check, NOT the rational certificate.
"""
import sys
sys.dont_write_bytecode=True
from fractions import Fraction as F
from pathlib import Path
import json,time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

BITS=((0,1,1,0),(1,1,0,0));LABEL=(0,1,2,0);ALPHA=F(1,50)
def legal(b,c):
    if c&1 and c&8:return b[0]<=b[3]
    if c&1:return b[0]==0 or all(b[h] for h in range(4) if c>>h&1)
    if c&8:return b[3]==1 or all(not b[h] for h in range(4) if c>>h&1)
    return True
ALL=tuple((e,c) for e in range(2) for c in range(1,16) if legal(BITS[e],c))

class Model:
    def __init__(self,N,mode='gate',conditional=True):
        self.N=N;self.mode=mode;self.conditional=conditional
        self.vars=[];self.flows=[];self.rhs=[];self.hc=[];self.loss=[{} for _ in range(4)];self.risk=[{} for _ in range(4)];self.depths=[0]*(N+1)
        self.build(0,(F(1),)*4,15,None)
    def new(self,depth,l,d,action):
        i=len(self.vars);self.vars.append((depth,l,d,action));return i
    def build(self,depth,l,d,parent):
        self.depths[depth]+=1;row={};allfail={}
        for label in range(3):
            i=self.new(depth,l,d,('stop',label));row[i]=F(1)
            for h in range(4):self.loss[h][i]=l[h]*(LABEL[h]!=label)
        if depth<self.N:
            for e,c in ALL:
                live=sum(l[h] for h in range(4) if d>>h&1)
                bad=sum(l[h] for h in range(4) if d>>h&1 and not c>>h&1)
                if bad>ALPHA*live:continue  # necessary for any HC-commit policy
                if self.mode=='gate_max' and (e,c) not in ((0,15),(1,3),(1,6),(1,12)):continue
                if self.mode=='ppr_hc' and any(4*l[h]>ALPHA*sum(l) and not c>>h&1 for h in range(4)):continue
                i=self.new(depth,l,d,('test',e,c));row[i]=F(1)
                subtree={i:bad/4}
                for h in range(4):
                    self.loss[h][i]=ALPHA*l[h]
                    self.risk[h][i]=l[h]*bool(d>>h&1 and not c>>h&1)
                for y in range(2):
                    lc=tuple(l[h]*F(4 if BITS[e][h]==y else 1,5) for h in range(4))
                    subtree.update(self.build(depth+1,lc,d&c,i))
                allfail.update(subtree)
                hc=dict(subtree);hc[i]-=ALPHA*live/4
                self.hc.append(hc)
        if parent is not None:row[parent]=-F(1)
        self.flows.append(row);self.rhs.append(int(parent is None))
        return allfail
    def solve(self):
        nv=len(self.vars)+1
        def matrix(rows):
            a=lil_matrix((len(rows),nv))
            for j,row in enumerate(rows):
                for i,v in row.items():a[j,i]=float(v)
            return a.tocsr()
        rows=[dict(row) for row in self.loss]
        for row in rows:row[nv-1]=-1
        rows+=self.risk
        if self.conditional:rows+=self.hc
        ub=[0]*4+[float(ALPHA)]*4+([0]*len(self.hc) if self.conditional else [])
        c=np.zeros(nv);c[-1]=1
        a=matrix(rows);eq=matrix(self.flows)
        sol=linprog(c,A_ub=a,b_ub=ub,A_eq=eq,b_eq=self.rhs,bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
        assert sol.success,sol.message
        return {'horizon':self.N,'mode':self.mode,'full_descendant_HC_rows':self.conditional,'value':sol.fun,'variables':nv,'history_nodes_by_depth':self.depths,'flow_rows':len(self.flows),'HC_rows_generated':len(self.hc),'largest_equality_residual':float(max(abs(eq@sol.x-self.rhs))),'largest_inequality_violation':float(max(a@sol.x-ub)),'state_risk':[sum(float(v)*sol.x[i] for i,v in row.items()) for row in self.risk]}

if __name__=='__main__':
    start=time.perf_counter();out=[]
    for mode,full in (('gate',True),('gate',False),('gate_max',True),('ppr_hc',True)):
        r=Model(5,mode,full).solve();out.append(r);print(r,flush=True)
    assert time.perf_counter()-start<60
    Path(__file__).with_name('realization_results.json').write_text(json.dumps(out,indent=2)+'\n')
