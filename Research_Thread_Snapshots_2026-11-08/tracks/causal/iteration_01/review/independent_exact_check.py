from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parent
ORIGINS=('A','B','C')
I={'A':1,'B':1,'C':0}
Q={'A':0,'B':1,'C':0}

def step(x,e):
    if e=='s': return (x,x)
    if e=='r': return ('pass','G')
    if x=='G': return ('pass','G')
    if x=='D': return ('fail','D')
    success=(e=='u' and x=='A') or (e=='v' and x=='B')
    return ('pass','G') if success else ('fail','D')

def exact_value(prior,kappa,need_i=False,need_q=False,depth=5,lam_i=None,lam_q=None):
    costs={'u':F(1,10),'v':F(1,5),'r':F(1),'s':kappa}
    @lru_cache(None)
    def value(B,remaining):
        mass=sum(prior[h] for h,x in B)
        answer=None
        actions=[]
        if all(x=='G' for h,x in B):
            i_ok=len({I[h] for h,x in B})==1
            q_ok=len({Q[h] for h,x in B})==1
            if (not need_i or i_ok) and (not need_q or q_ok):
                answer=F(0)
                if lam_i is not None:
                    m0=sum(prior[h] for h,x in B if I[h]==0)
                    m1=mass-m0
                    answer+=lam_i*min(m0,m1)/mass
                if lam_q is not None:
                    m0=sum(prior[h] for h,x in B if Q[h]==0)
                    m1=mass-m0
                    answer+=lam_q*min(m0,m1)/mass
                actions=['stop']
        if remaining:
            for e in costs:
                groups={}
                for h,x in B:
                    y,xp=step(x,e)
                    groups.setdefault(y,[]).append((h,xp))
                cand=costs[e]
                for entries in groups.values():
                    child=tuple(sorted(entries))
                    v,_=value(child,remaining-1)
                    if v is None:
                        cand=None
                        break
                    cand+=sum(prior[h] for h,x in child)/mass*v
                if cand is not None and (answer is None or cand<answer):
                    answer=cand; actions=[e]
                elif cand is not None and cand==answer:
                    actions.append(e)
        return answer,tuple(actions)
    return value(tuple((h,h) for h in ORIGINS),depth)

uniform={h:F(1,3) for h in ORIGINS}
checks=[]
for kappa in (F(1,4),F(1,3),F(13,30),F(1,2)):
    clair=F(13,30)
    expected=(min(F(23,30),kappa+clair), min(F(13,15),kappa+clair), kappa+clair)
    observed=[]
    for need_i,need_q in ((False,False),(False,True),(True,False)):
        value,acts=exact_value(uniform,kappa,need_i,need_q)
        observed.append(value)
        checks.append({'kappa':str(kappa),'need_initial':need_i,'need_qv':need_q,'value':str(value),'root_actions':acts})
    assert tuple(observed)==expected

# Nonuniform positive priors on all denominator-six compositions.
num_nonuniform=0
for ia in range(1,5):
    for ib in range(1,6-ia):
        ic=6-ia-ib
        if ic<=0: continue
        p={'A':F(ia,6),'B':F(ib,6),'C':F(ic,6)}
        for kappa in (F(1,4),F(1,2),F(1)):
            clair=p['A']/10+p['B']/5+p['C']
            formulas=(min(F(1),F(1,10)+1-p['A'],F(1,5)+1-p['B'],kappa+clair),min(F(1,5)+1-p['B'],kappa+clair),kappa+clair)
            for i,(need_i,need_q) in enumerate(((False,False),(False,True),(True,False))):
                observed,_=exact_value(p,kappa,need_i,need_q)
                assert observed==formulas[i],(p,kappa,need_i,need_q,observed,formulas[i])
                num_nonuniform+=1

num_soft=0
for li in [F(0),F(1,10),F(1,5),F(3,10),F(1,2),F(1)]:
    for lq in [F(0),F(1,10),F(1,5),F(3,10),F(1,2),F(1)]:
        observed,_=exact_value(uniform,F(1,2),lam_i=li,lam_q=lq)
        formula=min(F(23,30)+(li+lq)/3,F(13,15)+li/3,F(14,15))
        assert observed==formula,(li,lq,observed,formula)
        num_soft+=1

# Record the exact oracle erasure quantities for binary and full-origin labels.
def oracle_error(e,labels):
    fibers={}
    for h in ORIGINS:
        z=step(h,e)
        d=fibers.setdefault(z,{})
        d[labels[h]]=d.get(labels[h],F(0))+uniform[h]
    return 1-sum(max(d.values()) for d in fibers.values())
errors={e:{'initial_actuator':str(oracle_error(e,I)),'origin_qv':str(oracle_error(e,Q)),'full_origin':str(oracle_error(e,{h:h for h in ORIGINS}))} for e in ('u','v','r','s')}
result={'status':'PASS','enumeration_depth':5,'note':'Finite enumeration corroborates the analytic unbounded proof; it does not substitute for that proof.','uniform_cases':checks,'nonuniform_formula_assertions':num_nonuniform,'soft_loss_assertions':num_soft,'oracle_errors':errors}
(ROOT/'independent_exact_results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
