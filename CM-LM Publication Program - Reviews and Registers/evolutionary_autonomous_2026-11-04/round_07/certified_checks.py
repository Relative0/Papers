"""Round07 parameter identities, legal-word checks, and certified orbit boxes.

Uses existing Python/SymPy only. Exact comparisons or outward dyadic rounding;
no floating point affects a certificate. Finite tests supplement written proofs.
"""
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
import itertools, json, time
import sympy as sp

HERE = Path(__file__).resolve().parent
counts = {}
def check(group, condition):
    assert condition, group
    counts[group] = counts.get(group, 0) + 1

started = time.monotonic()
r, d, b, h = sp.symbols('r d b h')
C, A, B = 1/(2*b*h), 1/(2*b), (2*b+h)/(6*b*b*h*h)
D = (3*b+h)/(2*b*b*h)
def energy(rr, dd): return rr-C*dd**2-A*rr*dd+B*dd**3
dp, rp = d-(h+d)*r, r*(1-d/b)
drift = -3*B*r*d**3+A*r*r*d+D*r*r*d*d+3*B*r*r*d**3-B*(h+d)**3*r**3
check('symbolic', sp.expand(energy(rp,dp)-energy(r,d)-drift)==0)
check('symbolic', sp.expand(energy(r,dp)-energy(r,d)-drift-r*d/b*(1-A*dp))==0)
check('symbolic', sp.simplify(A*C-B-(h-4*b)/(12*b*b*h*h))==0)
bd = d*d/(2*b*(h+d))
bdp = sp.factor(dp.subs(r,bd))
certificate_gap = sp.factor(bdp**2/(2*b*(h+bdp))-rp.subs(r,bd))
target_gap = d**4*(1+b-d)/(8*b**3*(h+d)*(h+d-d*d/(2*b)))
check('symbolic', sp.factor((certificate_gap-target_gap).subs(h,1-b))==0)
check('symbolic', sp.simplify((2*b/h)*(2*b)/(2*b)-2*b/h)==0)
check('symbolic', sp.simplify((2*b/h)*(2*b)/b-4*b/h)==0)

def exact_step(z,q):
    rr,ss=z
    if max(z)<=q: u=rr*ss/q
    elif min(z)>=q: u=q+(rr-q)*(ss-q)/(1-q)
    else: u=min(z)
    return u,rr+ss-rr*ss

def word_path(z,word,alpha,beta):
    for letter in word: z=exact_step(z,alpha if letter else beta)
    return z

parameters=[(F(1,20),F(1,10)), (F(1,4),F(1,2)),
            (F(2,5),F(3,5)), (F(4,5),F(9,10)),
            (F(59,100),F(3,5)), (F(1,100),F(3,5))]
for alpha,beta in parameters:
    # Includes both sufficient-range endpoints, h != alpha, positive cubic,
    # near coincident modes, and a state-specific region outside the range.
    starts=[(alpha/2,beta/2),(alpha,beta),(beta,alpha),
            (alpha,beta+(1-beta)/2),(alpha/2,F(1))]
    for z in starts:
        ba=exact_step(exact_step(z,beta),alpha)
        ab=exact_step(exact_step(z,alpha),beta)
        check('exchange', all(x<=y for x,y in zip(ba,ab)))
        check('exchange', all(x<=y for x,y in zip(exact_step(z,beta),exact_step(z,alpha))))
        for K in (2,3,4):
            for length in range(1,8):
                periodic=tuple(int((t+1)%K==0) for t in range(length))
                target=word_path(z,periodic,alpha,beta)
                for word in itertools.product((0,1),repeat=length):
                    if any(all(letter==0 for letter in word[t:t+K]) for t in range(length-K+1)):
                        continue
                    actual=word_path(z,word,alpha,beta)
                    check('legal_word_order', all(x<=y for x,y in zip(target,actual)))

BITS=112
SCALE=1<<BITS
def units(x,up):
    n=x.numerator*SCALE
    return -((-n)//x.denominator) if up else n//x.denominator
def divround(n,den,up): return -((-n)//den) if up else n//den
def integer_step(z,q,up):
    rr,ss=z
    p,t=q.numerator,q.denominator
    if max(z)*t<=p*SCALE:
        u=divround(t*rr*ss,p*SCALE,up)
    elif min(z)*t>=p*SCALE:
        n=p*(t-p)*SCALE*SCALE+(t*rr-p*SCALE)*(t*ss-p*SCALE)
        u=divround(n,t*(t-p)*SCALE,up)
    else: u=min(z)
    return u,divround((rr+ss)*SCALE-rr*ss,SCALE,up)
def zero_cert(z,beta):
    rr,ss=z
    p,t=beta.numerator,beta.denominator
    dn=p*SCALE-t*ss
    return dn>0 and 2*p*t*rr*(SCALE-ss)<dn*dn
def positive_cert(z,beta): return z[1]*beta.denominator>=beta.numerator*SCALE

for alpha,beta in parameters:
    for q in (alpha,beta):
        for z in [(F(1,1000),F(1,1000)),(q,q),(q/2,(1+q)/2),((1+q)/2,(1+q)/2)]:
            exact=exact_step(z,q)
            lo=integer_step(tuple(units(x,False) for x in z),q,False)
            hi=integer_step(tuple(units(x,True) for x in z),q,True)
            check('directed_full_map', all(F(l,SCALE)<=v<=F(u,SCALE) for l,v,u in zip(lo,exact,hi)))

def classify(rr,ss,beta,limit=5000):
    lo=tuple(units(x,False) for x in (rr,ss))
    hi=tuple(units(x,True) for x in (rr,ss))
    for step in range(limit+1):
        if positive_cert(lo,beta): return 'positive',step
        if zero_cert(hi,beta): return 'zero',step
        lo=integer_step(lo,beta,False)
        hi=integer_step(hi,beta,True)
    return 'unresolved',limit

def interval_text(lo,hi):
    def decimal(x,up):
        scale=10**12
        n=divround(x.numerator*scale,x.denominator,up)
        return f'{n//scale}.{n%scale:012d}'
    return {'lower':str(lo),'upper':str(hi),'lower_decimal':decimal(lo,False),'upper_decimal':decimal(hi,True)}

rows=[]
for alpha,beta in parameters[:-1]:
    ss=beta/3
    dd=beta-ss
    lower=dd*dd/(2*beta*(1-ss))
    upper=2*lower
    class_steps=[]
    # Analytic A/B certificates initialize the strict critical bracket.
    for _ in range(12):
        midpoint=(lower+upper)/2
        kind,steps=classify(midpoint,ss,beta)
        check('critical_bracket',kind!='unresolved')
        class_steps.append(steps)
        if kind=='zero':lower=midpoint
        else:upper=midpoint
    check('critical_bracket',classify(lower,ss,beta)[0]=='zero')
    check('critical_bracket',classify(upper,ss,beta)[0]=='positive')
    lo=(units(lower,False),units(ss,False))
    hi=(units(upper,True),units(ss,True))
    count=0
    while not positive_cert(lo,beta) and count<20000:
        q=beta if count%2==0 else alpha
        lo=integer_step(lo,q,False)
        hi=integer_step(hi,q,True)
        count+=1
    check('critical_periodic_freeze',positive_cert(lo,beta))
    check('critical_periodic_freeze',0<lo[0]<=hi[0]<=units(alpha,True))
    row={'alpha':str(alpha),'beta':str(beta),'h':str(1-beta),
         'initial_s':str(ss),'implicit_initial_r':'phi_beta(s)',
         'critical_bracket':interval_text(lower,upper),
         'classifier_max_updates':max(class_steps),'K':2,
         'updates_to_certified_freeze':count,
         'G_2':interval_text(F(lo[0],2*SCALE),F(hi[0],2*SCALE))}
    rows.append(row)
    print('Critical K2:',alpha,beta,row['G_2']['lower_decimal'],row['G_2']['upper_decimal'],flush=True)

# Independent replay of the obstruction with 112 bits, rather than the
# reviewer's 80-bit enclosure. Also verify the exact quoted 80-bit cap.
beta,alpha=F(3,5),F(1,100)
z=(F(11,50),F(1,5))
for _ in range(3):z=exact_step(z,beta)
slack=(beta-z[1])**2/(2*beta*(1-z[1]))-z[0]
check('counterexample',slack==F(666485001263,272735592187500))
check('counterexample',slack>0)
lower_kind,lower_steps=classify(F(11,50),F(1,5),beta)
upper_kind,upper_steps=classify(F(6,25),F(1,5),beta)
check('counterexample',lower_kind=='zero' and lower_steps==3)
check('counterexample',upper_kind=='positive' and upper_steps==23)
x=sp.symbols('x')
gap=sp.factor(x*sp.Rational(1,5)/sp.Rational(3,5)-
              (sp.Rational(1,100)+(x-sp.Rational(1,100))*sp.Rational(19,100)/sp.Rational(99,100)))
check('counterexample',sp.simplify(gap-2*(35*x-2)/495)==0)
check('counterexample',gap.subs(x,sp.Rational(11,50))>0 and sp.diff(gap,x)>0)
hi=(units(F(6,25),True),units(F(1,5),True))
for n in range(30):hi=integer_step(hi,alpha if n%2==0 else beta,True)
cap=F(11,20)
rr,ss=(F(v,SCALE) for v in hi)
budget=2*rr/(1-cap/beta)
check('counterexample',0<rr<alpha and ss<cap<beta)
check('counterexample',cap-ss-budget>0)
quoted_r=F(364294600485702452729,302231454903657293676544)
quoted_s=F(629770882596016946421965,1208925819614629174706176)
quoted_slack=cap-quoted_s-2*quoted_r/(1-cap/beta)
check('counterexample',quoted_slack==F(830182727008321022239,6044629098073145873530880)>0)
obstruction={'alpha':str(alpha),'beta':str(beta),'critical_s':'1/5',
             'critical_r_bracket':['11/50','6/25'],'lower_exact_slack':str(slack),
             'upper_beta_crossing_updates':upper_steps,'alpha_beta_pairs':15,
             'independent_112bit_upper':[str(rr),str(ss)],'cap':str(cap),
             'strict_cap_slack':str(cap-ss-budget),
             'quoted_80bit_cap_slack':str(quoted_slack),
             'certified_consequence':'Alternating zero margin on entire critical bracket; G_K=0 for every K>=2.'}
result={'status':'PASS','code_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),
        'seconds':time.monotonic()-started,'bits':BITS,'assertions_by_group':counts,
        'assertions':sum(counts.values()),'parameter_pairs':[[str(a),str(b)] for a,b in parameters],
        'critical_periodic_examples':rows,'counterexample':obstruction,
        'limits':'Finite exact tests and certified enclosures supplement the continuous proof; no uniform parameter rate or historical priority is inferred.'}
(HERE/'certified_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print('PASS',sum(counts.values()),'assertions',json.dumps(counts),flush=True)
