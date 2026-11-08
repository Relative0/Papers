"""Exact exhaustive CPU certificates. Python standard library, no network.
Run python checks.py; writes checks.json beside this script.
"""
from fractions import Fraction as F
from itertools import product, combinations
from functools import lru_cache
from pathlib import Path
import json, time

PI=F(1,4)

@lru_cache(None)
def policies(depth):
    if depth==0: return (0,1)
    return (0,1)+tuple((a,b) for a in policies(depth-1) for b in policies(depth-1))

def run(tree,ys):
    n=0
    while isinstance(tree,tuple):
        tree=tree[ys[n]]
        n+=1
    return tree,n

def bern(bit,p): return p if bit else 1-p

def action(theta,p,reveal): return (p^theta) if reveal else theta

def enumerate_risk(tree,eps,s,lam):
    error=F(0); cost=F(0)
    for theta,n1,n2,d,e in product((0,1),repeat=5):
        mass=bern(theta,PI)*bern(n1,eps)*bern(n2,eps)*bern(d,s)*bern(e,lam)
        p,n=run(tree,(theta^n1,theta^n2))
        error+=mass*(p!=action(theta^d,p,e))
        cost+=mass*n
    return error,cost

def coefficients(tree,eps):
    r00,n=enumerate_risk(tree,eps,F(0),F(0))
    r10,_=enumerate_risk(tree,eps,F(1),F(0))
    r01,_=enumerate_risk(tree,eps,F(0),F(1))
    r11,_=enumerate_risk(tree,eps,F(1),F(1))
    return (r00,r10-r00,r01-r00,r11-r10-r01+r00,n)

def value(co,s,lam,c):
    a,b,d,e,n=co
    return a+b*s+d*lam+e*s*lam+c*n

def formula(eps,s,lam,c):
    u=s+(1-2*s)*PI
    base=(1-lam)*min(u,1-u)+lam*u
    alpha=(1-lam)*abs(1-2*s)
    if eps==F(1,4):
        gain=max(F(0),3*alpha/32-11*c/8)
    else:
        gain=max(F(0),3*alpha/16-c,111*alpha/512-41*c/32)
    return base-gain

def posterior(ys,eps):
    w=[]
    for theta in (0,1):
        mass=bern(theta,PI)
        for y in ys: mass*=bern(theta^y,eps)
        w.append(mass)
    return w[1]/sum(w)

def optimal_leaf_tree(shape,eps,history=()):
    if shape=='stop': return int(posterior(history,eps)>F(1,2))
    return tuple(optimal_leaf_tree(shape[i],eps,history+(i,)) for i in (0,1))

def adverse_payoff(q0,lam,visible,table):
    result=F(0)
    for p,e in product((0,1),repeat=2):
        key=tuple(v for name,v in [('P',p),('E',e)] if name in visible)
        theta=table[key]
        result+=bern(p,1-q0)*bern(e,lam)*(action(theta,p,e)==p)
    return result

def adversarial_value(lam,visible):
    keys=list(product((0,1),repeat=len(visible)))
    lines=[]
    for outputs in product((0,1),repeat=len(keys)):
        t=dict(zip(keys,outputs))
        v0=adverse_payoff(F(0),lam,visible,t)
        v1=adverse_payoff(F(1),lam,visible,t)
        lines.append((v0,v1-v0))
    candidates={F(0),F(1)}
    for (b,m),(d,n) in combinations(lines,2):
        if m!=n:
            q=(d-b)/(m-n)
            if 0<=q<=1: candidates.add(q)
    best=max((min(b+m*q for b,m in lines),q) for q in candidates)
    return best

def main():
    start=time.perf_counter(); allp=policies(2)
    assert len(allp)==38
    shapes={'none':'stop','one':('stop','stop'),
            'repeat_after_0':(('stop','stop'),'stop'),
            'repeat_after_1':('stop',('stop','stop')),
            'two_always':(('stop','stop'),('stop','stop'))}
    summary={}; grids=0
    for eps in (F(1,4),F(1,16)):
        co=[coefficients(p,eps) for p in allp]
        rows={}
        for name,shape in shapes.items():
            tree=optimal_leaf_tree(shape,eps)
            r,n=enumerate_risk(tree,eps,F(0),F(0))
            rows[name]={'pre_shock_Bayes_error':str(r),'expected_probes':str(n),'tree':tree}
        for si,li in product(range(9),range(5)):
            s=F(si,8); lam=F(li,4); alpha=(1-lam)*abs(1-2*s)
            thresholds=[F(3,44)*alpha] if eps==F(1,4) else [F(5,48)*alpha,F(3,16)*alpha]
            costs={F(0),F(1,64),F(1,4)}
            for t in thresholds:
                costs.update((t,t/2,t+F(1,1024),max(F(0),t-F(1,1024))))
            for c in costs:
                direct=min(value(v,s,lam,c) for v in co)
                assert direct==formula(eps,s,lam,c),(eps,s,lam,c,direct)
                grids+=1
        # Verify interpolation with direct path enumeration at interior parameters.
        for tree,v in zip(allp,co):
            r,n=enumerate_risk(tree,eps,F(1,4),F(1,4))
            assert r==value(v,F(1,4),F(1,4),F(0))
            assert n==v[-1]
        summary[str(eps)]={'structural_policy_certificate':rows,
                         'posteriors':{''.join(map(str,h)):str(posterior(h,eps))
                                      for h in ((0,),(1,),(1,0),(1,1))},
                         'all_38_policy_coefficients':[
                             {'tree':p,'risk_coefficients':[str(x) for x in v[:4]],'expected_probes':str(v[4])}
                             for p,v in zip(allp,co)]}
    e0,n=enumerate_risk((0,(0,1)),F(1,4),F(1,4),F(1,4))
    assert (e0,n)==(F(87,256),F(11,8))
    assert e0+n*F(1,64)==F(185,512)
    assert formula(F(1,4),F(1,4),F(0),F(1,64))==F(179,512)
    # Explicit posterior tracker equals compiled policy pathwise at all attainable histories.
    architecture=0
    for eps,s,ys in product((F(1,4),F(1,16)),(F(0),F(1,4),F(3,4),F(1)),product((0,1),repeat=2)):
        used=ys[:1] if ys[0]==0 else ys
        b=posterior(used,eps); u=s+(1-2*s)*b
        explicit=int(u>F(1,2))
        compiled=int(used==(1,1)) ^ int(s>F(1,2))
        assert explicit==compiled
        architecture+=1
    adversarial=[]
    for i in range(9):
        lam=F(i,8)
        expected=[min(F(1,2),1-lam),(1-lam)/2,min(lam,1-lam),F(0)]
        for visible,target in zip(((),('E',),('P',),('P','E')),expected):
            v,q=adversarial_value(lam,visible)
            assert v==target,(lam,visible,v,target)
            adversarial.append({'lambda':str(lam),'visible':list(visible),'value':str(v),'q0':str(q)})
    result={'status':'all exact assertions passed','deterministic_policies_per_fixture':38,
            'structural_stopping_trees':5,'frontier_grid_cases':grids,
            'proof_scope':'Continuum optimum proved in report by five-tree dominance; grids corroborate only.',
            'fixtures':summary,'architecture_pathwise_cases':architecture,
            'worked_case':{'s':'1/4','lambda':'1/4','cost':'1/64',
                           'no_probe_sealed_risk':'3/8','partial_gross_error':'87/256',
                           'partial_total_risk':'185/512','sealed_total_risk':'179/512',
                           'partial_net_improvement':'7/512'},
            'adversarial_visibility_cases':adversarial,'elapsed_seconds':round(time.perf_counter()-start,4)}
    Path(__file__).with_name('checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('fixtures','adversarial_visibility_cases')},indent=2))

if __name__=='__main__': main()
