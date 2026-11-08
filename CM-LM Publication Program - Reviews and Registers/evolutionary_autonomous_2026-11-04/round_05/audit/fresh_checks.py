"""Independent round-05 audit. No previous verifier is imported or executed."""
from pathlib import Path
from fractions import Fraction as Q
import hashlib, itertools, json, platform, sys, time
import sympy as sp

START=time.perf_counter()
HERE=Path(__file__).resolve().parent
ROUND=HERE.parent
checks=[]
def check(label, condition):
    if not condition: raise AssertionError(label)
    checks.append(label)
def exact(x): return str(x)
def box(lo,hi): return {'lower':exact(lo),'upper':exact(hi),'display_only':[float(lo),float(hi)]}
alpha=Q(2,5); beta=Q(3,5); h=Q(2,5)
A=Q(5,6); C=Q(25,12); B=Q(125,27); J=Q(25,12); L=Q(25,6)
r,d,u,v=sp.symbols('r d u v')
aa,bb,hh,cc=map(sp.Rational,[A,B,h,C])
rp=r*(1-d/sp.Rational(beta)); dp=d-(hh+d)*r
E=lambda x,y:x-cc*y*y-aa*x*y+bb*y**3
drift=sp.expand(E(rp,dp)-E(r,d))
claimed=-3*bb*r*d**3+aa*r*r*d+sp.Rational(275,36)*r*r*d*d+3*bb*r*r*d**3-bb*(hh+d)**3*r**3
check('exact energy drift',sp.expand(drift-claimed)==0)
check('weighted order >=5',all(2*pr+pd>=5 for (pr,pd),coef in sp.Poly(drift,r,d).terms()))
rs=-hh*v/(hh+u)
dn=dp.subs({r:rs,d:u},simultaneous=True)
rn=rp.subs({r:rs,d:u},simultaneous=True)
vn=-(hh+dn)*rn/hh
check('CF transformed u',sp.factor(dn-(u+hh*v))==0)
check('CF transformed v',sp.factor(vn-v*(1-u/sp.Rational(beta))*(1+hh*v/(hh+u)))==0)
check('change determinant nonzero',sp.diff(-(hh+d)*r/hh,r).subs(d,0)==-1)
check('energy constants',Q(125,9)<14 and A+Q(275,360)+3*B/100==Q(125,72)<2 and B*(h+Q(1,10))**3<1)
check('accumulated constant',4*(14+2*L+L*L/10)==Q(1733,18)<100)
check('critical cubic',A*C-B==-Q(625,216))
check('critical remainder',(100+A*Q(625,216))/(1-A/10)==Q(132725,1188)<120)
check('initial energy constant',100+L/(2*beta**2)==Q(11425,108)<106)
check('exit sum bound',(1+J/10)/h==Q(145,48)<4)
check('exit energy constant',C*J**2+A*L*J+B*J**3/100==Q(3115625,186624)<17)
check('transfer constant',106+100+17<250)
P=C*d**2-Q(625,216)*d**3
for expr in [P-120*d**4,P+120*d**4]:
    poly=sp.Poly(sp.diff(expr,d)/d,d)
    lower=sum(Q(coef)*(Q(1,100)**degree[0] if coef<0 else (1 if degree[0]==0 else 0)) for degree,coef in poly.terms())
    check('critical r enclosure monotonicity on entire interval',lower>0)
for expr in [d-(hh+d)*(P-120*d**4),d-(hh+d)*(P+120*d**4)]:
    poly=sp.Poly(sp.diff(expr,d),d)
    lower=sum(Q(coef)*(Q(1,100)**degree[0] if coef<0 else (1 if degree[0]==0 else 0)) for degree,coef in poly.terms())
    check('scalar map increasing on entire interval',lower>Q(98,100))
check('scalar map positive and contracts interval',(h+Q(1,100))*(C*Q(1,100)+120*Q(1,100)**3)<1 and C-Q(625,216)/100-120/Q(10000)>0)
dn_poly=sp.expand(d-(hh+d)*P)
a=-dn_poly.coeff(d,2); c=-dn_poly.coeff(d,3); b=a*a+c
check('reciprocal coefficients',(a,c,b,b/a)==(sp.Rational(5,6),sp.Rational(25,27),sp.Rational(175,108),sp.Rational(35,18)))
k=C/(2*beta)
check('margin leading coefficient',k/Q(a)**3==3)
check('margin logarithmic coefficient',-3*k*Q(b)/Q(a)**5==-21)
late_a=(r*v/sp.Rational(beta),r+v-r*v)
late_b=(r*(sp.Rational(beta)-d)/sp.Rational(beta),r*(sp.Rational(beta)-d)/sp.Rational(beta)+v-r*(sp.Rational(beta)-d)*v/sp.Rational(beta))
check('late exchange second gap',sp.factor(late_a[1]-late_b[1]-r*d*(1-v)/sp.Rational(beta))==0)

def U(q,r,s):
    if max(r,s)<=q: return r*s/q
    if min(r,s)>=q: return q+(r-q)*(s-q)/(1-q)
    return min(r,s)
def F(q,z):
    r,s=z
    return U(q,r,s),r+s-r*s
def H(z):
    return min(F(alpha,z)[0],F(beta,z)[0]),F(alpha,z)[1]
def le(z,w): return all(x<=y for x,y in zip(z,w))

# Every length-five word, including reversed-order and endpoint initial states.
for z in [(Q(1,5),Q(1,5)),(Q(4,5),Q(1,10)),(Q(1,4),Q(1,4)),(Q(1),Q(2,5))]:
    greedy=[z]
    for j in range(5):
        nxt=H(greedy[-1]); check('realizable greedy vector',nxt in (F(alpha,greedy[-1]),F(beta,greedy[-1])))
        greedy.append(nxt)
    for word in itertools.product((alpha,beta),repeat=5):
        state=z
        for j,q in enumerate(word,1):
            state=F(q,state);check('all-word lower envelope',le(greedy[j],state))

z=(Q(1,4),Q(1,4)); prefix=[min(z)]
for j in range(6): z=H(z);prefix.append(min(z))
margin=Q(61092616455638341346440042635544341488992859375,2372982497830573269370006032025176143104900595712)
check('six-step freeze',z[1]>=beta and z[0]<alpha and H(z)[0]==z[0])
check('full prefix factor one half',z[0]/2==margin==min(prefix)/2)

z=(Q(1,5),Q(1,5))
for _ in range(12):z=F(beta,z)
cap=Q(27,50)
check('fair-zero cap after 12 beta',z[1]<cap and 2*z[0]/(1-cap/beta)<cap-z[1])

exchange=[]
for dd in [Q(1,10),Q(1,100),Q(1,1000)]:
    for factor in [Q(1,2),Q(1),Q(3,2)]:
        rr=factor*C*dd**2
        state=(rr,beta-dd)
        delayed=F(alpha,F(beta,state));earlier=H(F(alpha,state))
        check('representative late-strip domain',rr<alpha<state[1]<F(beta,state)[1]<beta)
        check('representative delayed vector order',le(delayed,earlier))
        exchange.append({'d':str(dd),'r':str(rr),'delayed':list(map(str,delayed)),'early':list(map(str,earlier))})

# Fresh outward rounding at 192 binary bits. All decisions use exact fractions.
SCALE=1<<192
def down(x):return Q(x.numerator*SCALE//x.denominator,SCALE)
def up(x):return -down(-x)
def Pq(x):return C*x*x-Q(625,216)*x*x*x
def scalar_lo(x):return x-(h+x)*(Pq(x)+120*x**4)
def scalar_hi(x):return x-(h+x)*(Pq(x)-120*x**4)
lo=hi=Q(1,100)
fixed=[]
displays={100:(Q('0.164172987'),Q('0.384487588')),1000:(Q('1.937170395'),Q('2.268571050'))}
for n in range(1,1001):
    lo,hi=down(scalar_lo(lo)),up(scalar_hi(hi))
    if n in displays:
        rlo=Pq(lo)-120*lo**4;rhi=Pq(hi)+120*hi**4
        mlo=n**3*(rlo*lo/beta-250*hi**4)/2
        mhi=n**3*(rhi*hi/beta+250*hi**4)/2
        # This direct interval formula is slightly wider on its lower end than
        # optimizing the complete scalar margin expression; record honestly.
        fixed.append({'n':n,'d':box(lo,hi),'n3M':box(mlo,mhi)})
        check('published fixed-state display contains fresh enclosure',displays[n][0]<=mlo<=mhi<=displays[n][1])
        check('fixed-orbit nonempty positive bounds',0<mlo<mhi<3)
        check('fixed scalar stays local',0<lo<=hi<=Q(1,100))

# Actual greedy dynamics from the entire proved cubic critical-input enclosure.
# This varies the initial critical state; it is not a fixed-state asymptotic.
protective=[]
for dd in [Q(1,100),Q(1,200),Q(1,500),Q(1,1000)]:
    rlo=Pq(dd)-120*dd**4;rhi=Pq(dd)+120*dd**4
    lower=F(alpha,(rlo,beta-dd));upper=F(alpha,(rhi,beta-dd))
    for t in range(1,100001):
        if lower[1]>=beta:break
        lower=tuple(down(x) for x in H(lower))
        upper=tuple(up(x) for x in H(upper))
    else:raise AssertionError('no certified freeze')
    check('box terminal freeze',lower[1]>=beta and upper[0]<alpha and lower[0]>0)
    check('sharp coefficient inside corroborating box',lower[0]/(2*dd**3)<k<upper[0]/(2*dd**3))
    check('explicit transfer all-box error',max(abs(lower[0]-rhi*dd/beta),abs(upper[0]-rlo*dd/beta))<=250*dd**4)
    protective.append({'d':str(dd),'certified_freeze_steps':t,'M_over_d3':box(lower[0]/(2*dd**3),upper[0]/(2*dd**3)),'R':box(lower[0],upper[0])})

snapshot=(ROUND/'review_snapshot.tex').read_bytes()
check('expected snapshot hash',hashlib.sha256(snapshot).hexdigest()=='5cd1be88831e8facbaba34bff5cd80c18539289914fb69a6ddf1552a92b42342')
retained=[]
for sub,files in [('round_02',['certified_checks.py','certified_results.json','independent_round02_checks.py','independent_round02_checks.json']),('round_03',['certified_checks.py','certified_results.json','reviewer_independent_checks.py','reviewer_independent_checks.json']),('round_04',['reviewer_checks.py','reviewer_checks.json','hostile_review_v1.txt','ISSUES_AND_RESPONSE.txt'])]:
    for file in files:
        path=ROUND.parent/sub/file
        check('retained package path exists',path.is_file())
        retained.append({'path':'../'+sub+'/'+file,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})

receipt={'status':'PASS','assertions':len(checks),'snapshot_sha256':hashlib.sha256(snapshot).hexdigest(),'runtime':{'executable':sys.executable,'python':sys.version,'sympy':sp.__version__,'platform':platform.platform(),'seconds':time.perf_counter()-START,'rounding_bits':192},'symbolic':{'drift':str(drift),'boundary_cubic':str(A*C-B),'reciprocal_a':str(a),'reciprocal_b':str(b),'leading':3,'logarithmic':-21},'fixed_orbit_fresh':fixed,'varying_critical_protective_boxes':protective,'deadline_exchanges':exchange,'retained_path_receipts':retained,'checks':checks}
(HERE/'fresh_results.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(json.dumps({k:receipt[k] for k in ['status','assertions','snapshot_sha256','runtime','fixed_orbit_fresh','varying_critical_protective_boxes']},indent=2))
