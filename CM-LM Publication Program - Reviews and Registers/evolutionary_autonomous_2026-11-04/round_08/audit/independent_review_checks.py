"""Fresh targeted checks; no imports of earlier audit implementations."""
from fractions import Fraction as F
from pathlib import Path
import json
import sympy as s

out = {}
r,d,b,h = s.symbols('r d beta h', positive=True)
C=1/(2*b*h); A=1/(2*b); B=(2*b+h)/(6*b*b*h*h)
D=(3*b+h)/(2*b*b*h)
def E(r,d): return r-C*d*d-A*r*d+B*d**3
rp=r*(1-d/b); dp=d-(h+d)*r
claimed=-3*B*r*d**3+A*r*r*d+D*r*r*d*d+3*B*r*r*d**3-B*(h+d)**3*r**3
assert s.simplify(E(rp,dp)-E(r,d)-claimed)==0
assert s.simplify(E(r,dp)-E(rp,dp)-r*d/b*(1-A*dp))==0
inner=d*d/(2*b*(h+d))
newd=s.factor(dp.subs(r,inner))
residual=s.factor(newd**2/(2*b*(h+newd))-rp.subs(r,inner))
expected=d**4*(1+b-d)/(8*b**3*(h+d)*(h+d-d*d/(2*b)))
assert s.simplify((residual-expected).subs(h,1-b))==0
assert s.simplify(A*C-B-(h-4*b)/(12*b*b*h*h))==0
out['symbolic_identities']=['energy drift (h independent)','kick (h independent)','inner certificate (h=1-beta)','critical cubic coefficient']

def step(r,s,q):
    if r<=q and s<=q: u=r*s/q
    elif r>=q and s>=q: u=q+(r-q)*(s-q)/(1-q)
    else: u=min(r,s)
    return u,r+s-r*s
def rounded_step(r,s,q,up):
    z=step(r,s,q)
    den=1<<80
    def rnd(x):
        n=x.numerator*den
        return F((n+x.denominator-1)//x.denominator if up else n//x.denominator,den)
    return tuple(map(rnd,z))
bq=F(3,5); aq=F(1,100)
z=(F(11,50),F(1,5))
for _ in range(3): z=step(*z,bq)
dd=bq-z[1]
slack=dd*dd/(2*bq*(1-z[1]))-z[0]
assert slack==F(666485001263,272735592187500)>0
out['lower_bracket_slack']=str(slack)
z=(F(6,25),F(1,5))
for n in range(1,24):
    z=rounded_step(*z,bq,False)
    if z[1]>=bq: break
assert n==23 and z[1]>bq
out['upper_bracket_crossing']={'update':n,'lower_s':str(z[1])}
z=(F(6,25),F(1,5))
for _ in range(15):
    z=rounded_step(*z,aq,True)
    z=rounded_step(*z,bq,True)
assert z==(F(364294600485702452729,302231454903657293676544),F(629770882596016946421965,1208925819614629174706176))
c=F(11,20)
slack=c-z[1]-2*z[0]/(1-c/bq)
assert slack==F(830182727008321022239,6044629098073145873530880)>0
out['alternating_upper_corner']=[str(v) for v in z]
out['infinite_cap_slack']=str(slack)
rr=s.symbols('r')
assert s.simplify(rr/3-(s.Rational(1,100)+(rr-s.Rational(1,100))*s.Rational(19,100)/s.Rational(99,100))-2*(35*rr-2)/495)==0
cc=C.subs({b:s.Rational(3,5),h:s.Rational(2,5)})
ee=(A*C-B).subs({b:s.Rational(3,5),h:s.Rational(2,5)})
assert cc==s.Rational(25,12) and ee==-s.Rational(625,216)
aa=s.Rational(5,6); bb=s.Rational(175,108)
pref=cc/(2*s.Rational(3,5))
assert pref/aa**3==3
assert -3*pref*bb/aa**5==-21
out['logarithmic_coefficients']=[3,-21]
Path(__file__).with_name('independent_review_checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))
