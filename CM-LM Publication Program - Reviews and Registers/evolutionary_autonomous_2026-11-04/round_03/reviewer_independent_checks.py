"""Independent exact and directed-interval checks for round-03 rate mechanism.
No root round_03 code imported. Writes only reviewer_independent_checks.json.
"""
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
import json

q=F(3,5); h=F(2,5); alpha=h
A=1/(2*q); C=1/(2*q*h); B=(1+q)/(6*q*q*h*h)
D=(1+2*q)/(2*q*q*h); K=1/(q*h)
counts=Counter()

def check(name, ok):
    if not ok: raise AssertionError(name)
    counts[name]+=1

def energy(r,d): return r-C*d*d-A*r*d+B*d**3

def drift(r,d):
    return -3*B*r*d**3+A*r*r*d+D*r*r*d*d+3*B*r*r*d**3-B*(h+d)**3*r**3

def U(r,s,p):
    if max(r,s)<=p: return r*s/p
    if min(r,s)>=p: return p+(r-p)*(s-p)/(1-p)
    return min(r,s)

def step(r,s,mode=None):
    return (min(U(r,s,alpha),U(r,s,q)) if mode is None else U(r,s,mode), r+s-r*s)

BITS=144; SCALE=1<<BITS
def down(x): return F(x.numerator*SCALE//x.denominator,SCALE)
def up(x): return F(-((-x.numerator*SCALE)//x.denominator),SCALE)
def boxed_step(box, mode=None):
    rl,ru,sl,su=box
    lo=step(rl,sl,mode); hi=step(ru,su,mode)
    result=(down(lo[0]),up(hi[0]),down(lo[1]),up(hi[1]))
    assert 0<=result[0]<=result[1]<=1 and 0<=result[2]<=result[3]<=1
    return result

def display(x, upper=False, digits=18):
    scale=10**digits
    n=(-((-x.numerator*scale)//x.denominator) if upper else x.numerator*scale//x.denominator)
    return str(n//scale)+'.'+str(n%scale).zfill(digits)

delta=F(1,10)
derived=(3*B+A*K+D*K*delta+3*B*K*delta**2+B*(h+delta)**3*K*K*delta)/h
check('explicit_energy_constant',derived==F(1720625,31104) and derived<56)
check('critical_cubic_coefficient',C*A-B==-F(625,216))

for i in range(1,101):
    d=F(i,1000)
    for factor in (F(1,10),F(1,2),F(1)):
        r=factor*K*d*d
        rp=r*(1-d/q); dp=d-(h+d)*r
        check('exact_energy_drift',energy(rp,dp)-energy(r,d)==drift(r,d))
        check('critical_local_drift_bound',abs(drift(r,d))<=F(112,5)*r*d**3)
        epsilon=r*d/q
        check('exact_kick_energy_difference',energy(r,dp)-energy(rp,dp)==epsilon*(1-A*dp))

# Critical r at s=q-d is genuinely enclosed by the proved |E|<=56d^4,
# not identified with a floating approximation to the implicit graph.
examples=[]
for d in (F(1,100),F(1,200),F(1,500),F(1,1000)):
    rlo=(C*d*d-B*d**3-56*d**4)/(1-A*d)
    rhi=(C*d*d-B*d**3+56*d**4)/(1-A*d)
    s=q-d
    check('critical_input_interval_domain',0<rlo<=rhi<alpha<s<q)
    box=(down(rlo),up(rhi),down(s),up(s))
    box=boxed_step(box,alpha)
    for t in range(150001):
        if box[2]>=q and box[1]<=alpha:
            lo,hi=box[0]/2,box[1]/2
            check('certified_escape_freeze',lo>0)
            ratio_lo,ratio_hi=lo/d**3,hi/d**3
            examples.append({'d':str(d),'critical_r_lower':str(rlo),'critical_r_upper':str(rhi),
                             'greedy_steps_after_kick':t,
                             'original_margin_lower':str(lo),'original_margin_upper':str(hi),
                             'margin_decimal_outward':[display(lo),display(hi,True)],
                             'M_over_d_cubed_decimal_outward':[display(ratio_lo),display(ratio_hi,True)],
                             'asymptotic_coefficient_in_d':'125/72',
                             'certificate':'Critical input enclosed using proven |E|<=56d^4; all interval trajectories escape then freeze.'})
            break
        box=boxed_step(box)
    else:
        raise RuntimeError('work cap reached; no assertion about unresolved input')

receipt={'status':'PASS','assertions':sum(counts.values()),'counts':dict(counts),
         'energy_constant_derived':str(derived),'energy_constant_used':'56',
         'directed_interval_bits':BITS,'examples':examples,
         'limits':'Checks corroborate identities and local critical-input kick margins. The examples vary d along the critical curve; they are not a finite-grid proof of fixed-initial-state n asymptotics. Decimals are outward displays only.'}
Path(__file__).with_suffix('.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print('PASS',receipt['assertions'],'checks')
for e in examples: print(e['d'],e['greedy_steps_after_kick'],e['M_over_d_cubed_decimal_outward'])
