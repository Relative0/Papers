"""Exact algebra audit only. No simulation, fitting, LP, or experimental trials."""
from fractions import Fraction as F
from itertools import product
import json,hashlib,datetime
from pathlib import Path
root=Path(__file__).resolve().parents[2]
out=root/'outputs/cross_thread_audit'
checks=[]
def record(name,condition):
    assert condition,name
    checks.append(name)
pi=[F(2,5),F(2,5),F(1,5)]
s=[F(4,5),F(-4,5),F(0)]
a=F(3,4)*sum(p*x*x for p,x in zip(pi,s))
d=F(3,5)*a
record('Primary correlation a=48/125; reference coefficient d=144/625',a==F(48,125) and d==F(144,625))
def add(x,y):return tuple(a+b for a,b in zip(x,y))
def scale(x,c):return tuple(a*c for a in x)
def direct(c,p,q1,q2):
    val=(F(0),F(0))
    for theta,l,m in product(range(2),range(3),range(3)):
        pc=(1+s[l]*(-1)**c)/2
        pp=(1+s[m]*(-1)**(p+theta))/2
        trans=F(3,4)*(l==m)+F(1,4)*pi[m]
        f1,f2=q1^theta,q2^theta
        ref=(F(3,5),F(1)) if (f1,f2)==(0,0) else ((F(0),F(1)) if (f1,f2)==(1,1) else (F(1,5),F(-1)))
        val=add(val,scale(ref,F(1,2)*pi[l]*trans*pc*pp))
    return val
rows=[];groups={'D':(F(0),F(0)),'+':(F(0),F(0)),'-':(F(0),F(0))}
for c,p,q1,q2 in product(range(2),repeat=4):
    directlaw=direct(c,p,q1,q2)
    sign=(-1)**(c+p+q1)
    group='D' if q1!=q2 else ('+' if sign==1 else '-')
    closed=(F(1,20),F(-1,4)) if group=='D' else ((F(3,5)+d*sign)/8,F(1,4))
    record('Likelihood coefficients for '+''.join(map(str,(c,p,q1,q2))),directlaw==closed)
    groups[group]=add(groups[group],directlaw)
    rows.append({'record':[c,p,q1,q2],'constant':str(directlaw[0]),'t_coefficient':str(directlaw[1]),'category':group})
record('Category masses and total normalization',groups=={'D':(F(2,5),F(-2)),'+':(F(519,1250),F(1)),'-':(F(231,1250),F(1))} and add(add(groups['D'],groups['+']),groups['-'])==(F(1),F(0)))
bound=1/F(519,1250)+1/F(231,1250)+4/F(8,25)
record('Full-record chi-square coefficient <21',bound<21)
# Polynomial coefficient identities supply a finite algebra check of the proof.
import sympy as S
l,h,B,V,W,Z=S.symbols('l h B V W Z',real=True)
K=S.Rational(3,5)-8*h; M=1+K; L=K+S.Rational(3,5)+2*l; R=2+K
C=K*W-4*B-M*V-Z
coverage=B+C+(S.Rational(3,5)+2*l)*W+(S.Rational(2,5)-2*l)*V
record('Interval coverage elimination identity',S.expand(coverage-(L*(W-V)-3*B-Z))==0)
record('Cost lower-bound identity',S.simplify((C+2*W)-R/L*coverage-(V+(3*R/L-4)*B+(R/L-1)*Z))==0)
record('Capacity constraint identity',S.expand((B+C+W)-(M*(W-V)-3*B-Z))==0)
record('Coverage slack formula',S.expand(L-(S.Rational(3,4)*M-2*(h-l)))==0)
A,dd=S.symbols('A dd',positive=True)
record('Strict Fisher information improvement identity',S.simplify(4*A/(A*A-dd*dd)-4/A-4*dd*dd/(A*(A*A-dd*dd)))==0)
record('Worst interval cost slope monotone at fixed width',S.simplify(S.diff((S.Rational(13,5)-8*h)/(S.Rational(6,5)-6*h-2*dd),h)-(6+16*dd)/(S.Rational(6,5)-6*h-2*dd)**2)==0)
data={'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','scope':'Exact Fraction enumeration of likelihood coefficients and symbolic algebra identities; no random sampling, fitting, optimization, or empirical performance study','checks':checks,'checks_count':len(checks),'likelihood_table':rows,'chi_square_coefficient_bound':str(bound),'limitations':'Does not mechanically certify the whole analytic proof or historical novelty. Lower-bound argument and inequality directions require the accompanying derivation.'}
(out/'PAID_CALIBRATION_THEORY_CHECKS.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({'status':data['status'],'checks_count':len(checks),'scope':data['scope']},indent=2))
