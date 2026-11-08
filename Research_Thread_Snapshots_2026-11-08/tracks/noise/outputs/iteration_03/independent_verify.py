"""Independent standard-library exact verifier; imports no optimizer code."""
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[2]
QS={'q':(0,1,1,0),'r':(1,1,0,0)}
TARGET=(0,1,2,0)
LEGAL=tuple([('q',c) for c in (1,2,3,4,5,6,7,8,9,11,13,15)]+[('r',c) for c in (1,2,3,4,6,8,12)])
MAXIMAL=(('q',15),('r',3),('r',6),('r',12))
def num(e,y,h):return 1+3*(QS[e][h]==y)
def total(l,d):return sum(l[h] for h in range(4) if d&(1<<h))
def nextlike(l,e,y):return tuple(l[h]*num(e,y,h) for h in range(4))
def fmat(m):return tuple(tuple(F(x) for x in row) for row in m)

def evaluate(policy,N,mode,alpha):
    metrics=[[F(0),F(0),F(0)] for _ in range(4)]
    rows=[]
    def failure(p,h):
        if p[0]=='stop':return F(0)
        _,e,c,p0,p1=p
        if not(c&(1<<h)):return F(1)
        return sum((F(num(e,y,h),5)*failure(p[y+3],h) for y in (0,1)),F(0))
    def walk(p,l,d,depth,path):
        assert depth<=N
        if p[0]=='stop':
            label=p[1];assert label in (0,1,2)
            for h in range(4):
                prob=F(l[h],5**depth)
                metrics[h][0]+=prob*(not(d&(1<<h)))
                metrics[h][1]+=prob*(label!=TARGET[h])
                metrics[h][2]+=prob*depth
            return
        assert depth<N
        _,e,c,p0,p1=p
        assert (e,c) in LEGAL
        if mode=='gate_max':assert(e,c) in MAXIMAL
        core=sum(1<<h for h in range(4) if 4*l[h]>alpha*sum(l))
        if mode in ('ppr','ppr_hc'):assert core&c==core
        rho=sum((l[h]*failure(p,h) for h in range(4) if d&(1<<h)),F(0))/total(l,d)
        beta=F(total(l,d&~c),total(l,d))
        if mode in ('gate','gate_max','ppr_hc'):assert rho<=alpha,(path,rho)
        rows.append({'path':path,'risk':str(rho),'immediate':str(beta),'C':c,'D':d})
        for y in (0,1):walk(p[y+3],nextlike(l,e,y),d&c,depth+1,path+e+str(y)+'/')
    walk(policy,(1,1,1,1),15,0,'')
    return tuple(tuple(x) for x in metrics),rows

def dual_min(N,w,lam,price,mode,alpha):
    acts=MAXIMAL if mode=='gate_max' else LEGAL
    @lru_cache(None)
    def dp(l,d,n):
        best=min(sum(w[h]*l[h]*(TARGET[h]!=k) for h in range(4)) for k in (0,1,2))
        if n==0:return best
        core=sum(1<<h for h in range(4) if 4*l[h]>alpha*sum(l))
        live=total(l,d)
        for e,c in acts:
            if mode in ('ppr','ppr_hc') and core&c!=core:continue
            if mode in ('gate','gate_max','ppr_hc') and total(l,d&~c)>alpha*live:continue
            v=price*sum(w[h]*l[h] for h in range(4))
            v+=sum(lam[h]*l[h] for h in range(4) if d&(1<<h) and not c&(1<<h))
            v+=sum((dp(nextlike(l,e,y),d&c,n-1)/5 for y in (0,1)),F(0))
            best=min(best,v)
        return best
    z=dp((1,1,1,1),15,N)
    return z,dp.cache_info().currsize

def verify(c):
    N=c['horizon'];mode=c['mode'];alpha=F(1,50);price=F(c['price']);delta=F(c['delta'])
    w=tuple(map(F,c['dual']['w']));lam=tuple(map(F,c['dual']['lambda']))
    assert sum(w)==1 and min(w+lam)>=0
    agg=[[F(0)]*3 for _ in range(4)]; weights=F(0);maxrho=F(0);violations=0;gates=0
    for component in c['mixture']:
        weight=F(component['weight']);assert weight>=0;weights+=weight
        m,rows=evaluate(component['policy'],N,mode,alpha)
        assert m==fmat(component['metrics'])
        for h in range(4):
            for k in range(3):agg[h][k]+=weight*m[h][k]
        for row in rows:
            rho=F(row['risk']);maxrho=max(maxrho,rho);violations+=rho>alpha;gates+=1
    assert weights==1
    agg=tuple(tuple(x) for x in agg);assert agg==fmat(c['state_metrics'])
    if c['risk_type']=='state':assert max(row[0] for row in agg)<=delta
    else:assert sum(row[0] for row in agg)/4<=delta
    obj=max(row[1]+price*row[2] for row in agg)
    assert obj==F(c['objective'])
    minimum,states=dual_min(N,w,lam,price,mode,alpha)
    bound=minimum-delta*sum(lam)
    assert minimum==F(c['dual']['minimum_weighted_value'])
    assert bound==F(c['dual']['bound'])==obj
    return {'mode':mode,'objective':str(obj),'dual':str(bound),'pricing_states':states,'mixture_components':len(c['mixture']),'evaluated_commits':gates,'maximum_component_HC_risk':str(maxrho),'HC_violations':violations,'state_metrics':[[str(x) for x in row] for row in agg]}

if __name__=='__main__':
    cert=json.loads((ROOT/'outputs/iteration_03/certificates.json').read_text())
    results=[]
    for c in cert:
        r=verify(c);results.append(r);print(json.dumps(r),flush=True)
    Path(__file__).with_name('independent_verification_results.json').write_text(json.dumps(results,indent=2))
    print('All exact primal, dual, and policy checks passed:',len(results),flush=True)
