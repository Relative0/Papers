"""Independent round-04 checks of the complete immutable source snapshot.

Does not import or run earlier verifiers. Fractions/directed dyadic boxes are
used for finite dynamics; SymPy is used for independent symbolic identities.
These finite checks supplement, rather than replace, the accompanying review.
"""
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
import hashlib
import json
import sys
import sympy as sp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SNAPSHOT_HASH = 'a351ed9365554521ada54770e84b0506e1d56e88113900ce753418db8cb5bac0'
a, b, h = Q(2, 5), Q(3, 5), Q(2, 5)
A, C, B, J, L = Q(5, 6), Q(25, 12), Q(125, 27), Q(25, 12), Q(25, 6)
COUNT = 0
OUT = {}

def check(test, label):
    global COUNT
    COUNT += 1
    if not test:
        raise AssertionError(label)

def u(r, s, q):
    if max(r, s) <= q:
        return r*s/q
    if min(r, s) >= q:
        return q+(r-q)*(s-q)/(1-q)
    return min(r, s)

def f(z, q):
    r, s = z
    return u(r, s, q), r+s-r*s

def greedy(z):
    lo, hi = f(z, a), f(z, b)
    return min(lo[0], hi[0]), lo[1]

def cert(s):
    return (b-s)**2/(2*b*(1-s))

BITS = 180
DEN = 1 << BITS
def down(x):
    return Q((x.numerator*DEN)//x.denominator, DEN)
def up(x):
    return Q(-((-x.numerator*DEN)//x.denominator), DEN)
def box_step(box, mode=None):
    lo, hi = box
    step = greedy if mode is None else lambda z: f(z, mode)
    return tuple(map(down, step(lo))), tuple(map(up, step(hi)))

def classify(r, s, limit=30000):
    box = ((r, s), (r, s))
    for t in range(limit+1):
        lo, hi = box
        if lo[1] >= b:
            return 'POSITIVE', t, box
        if hi[1] < b and hi[0] < cert(hi[1]):
            return 'ZERO', t, box
        box = box_step(box)
    raise AssertionError('inconclusive classification')

def pair(x):
    return {'fraction': str(x), 'decimal_approximation': float(x)}

snapshot = HERE/'review_snapshot_v1.tex'
digest = hashlib.sha256(snapshot.read_bytes()).hexdigest()
check(digest == SNAPSHOT_HASH, 'exact immutable snapshot hash')
OUT['snapshot_sha256'] = digest
OUT['runtime'] = {'python_executable':sys.executable,'python_version':sys.version,'sympy_version':sp.__version__,'external_dependency':'sympy (already installed; no installation performed)'}

# Derive the displayed drift from substitution, not from a previous verifier.
r, d = sp.symbols('r d')
sq = lambda q: sp.Rational(q.numerator, q.denominator)
E = lambda x, y: x-sq(C)*y*y-sq(A)*x*y+sq(B)*y**3
rp, dp = r*(1-d/sq(b)), d-(sq(h)+d)*r
drift = sp.expand(E(rp, dp)-E(r, d))
claimed = -3*sq(B)*r*d**3+sq(A)*r*r*d+sp.Rational(275,36)*r*r*d*d+3*sq(B)*r*r*d**3-sq(B)*(sq(h)+d)**3*r**3
check(sp.expand(drift-claimed) == 0, 'drift identity')
check(all(i*2+j > 4 for (i,j), coeff in sp.Poly(drift,r,d).terms()), 'weighted cancellation through four')
OUT['independent_drift'] = str(drift)

# Rational certificate boundary gap and transformed nilpotent map.
rr=d*d/(2*sq(b)*(sq(h)+d))
dd=sp.expand(d-(sq(h)+d)*rr)
gap=sp.factor(dd**2/(2*sq(b)*(sq(h)+dd))-rr*(1-d/sq(b)))
gap_claim=d**4*(1+sq(b)-d)/(8*sq(b)**3*(sq(h)+d)*(sq(h)+d-d*d/(2*sq(b))))
check(sp.cancel(gap-gap_claim) == 0, 'rational zero-boundary identity')
uu,vv=sp.symbols('u v')
rsub=-sq(h)*vv/(sq(h)+uu)
new_d=uu-(sq(h)+uu)*rsub
new_r=rsub*(1-uu/sq(b))
new_v=-(sq(h)+new_d)*new_r/sq(h)
check(sp.cancel(new_d-uu-sq(h)*vv)==0,'nilpotent u map')
check(sp.cancel(new_v-vv*(1-uu/sq(b))*(1+sq(h)*vv/(sq(h)+uu)))==0,'nilpotent v map')

# Every constant in the conservative transfer proof, all exact rationals.
constants = {
 'drift_r_d3': 3*B,
 'drift_r2_d': A+Q(275,36)/10+3*B/100,
 'drift_r3': B*(h+Q(1,10))**3,
 'accumulated': 4*(14+2*L+L*L/10),
 'cubic_remainder': (100+A*Q(625,216))/(1-A/10),
 'initial_error': 100+L/(2*b*b),
 'sum_to_exit': (1+J/10)/h,
 'exit_error': C*J*J+A*L*J+B*J**3/100,
}
for key, cap in [('drift_r_d3',14),('drift_r2_d',2),('drift_r3',1),('accumulated',100),('cubic_remainder',120),('initial_error',106),('sum_to_exit',4),('exit_error',17)]:
    check(constants[key] < cap, key)
check(J==(h+Q(1,10))*L,'overshoot constant')
check(106+100+17 < 250,'transfer total')
OUT['independent_constants']={k:pair(v) for k,v in constants.items()}

cubic=A*C-B
quadratic_d=h*C
cubic_d=C+h*cubic
reciprocal_b=quadratic_d**2+cubic_d
reciprocal_log=reciprocal_b/quadratic_d
inv_lead=1/quadratic_d
inv_log=-reciprocal_log/quadratic_d**2
margin_d3=C/(2*b)
margin_lead=margin_d3*inv_lead**3
margin_log=margin_d3*3*inv_lead**2*inv_log
check(cubic == -Q(625,216), 'critical cubic')
check((quadratic_d,cubic_d)==(Q(5,6),Q(25,27)),'critical d recurrence')
check((reciprocal_b,reciprocal_log)==(Q(175,108),Q(35,18)),'reciprocal constants')
check((margin_lead,margin_log)==(3,-21),'original-coordinate asymptotic coefficients')
OUT['asymptotic_coefficients']={k:str(v) for k,v in [('critical_cubic',cubic),('d_quadratic',quadratic_d),('d_cubic',cubic_d),('reciprocal_b',reciprocal_b),('reciprocal_log',reciprocal_log),('margin_lead',margin_lead),('margin_log',margin_log)]}

# Independently check every displayed finite boundary bracket, via the exact
# decimal outward endpoints (no retained endpoint receipt used here).
brackets=[('0.1','0.348886329808','0.348891556688'),('0.2','0.229526262871','0.229532953277'),('0.3','0.137358682740','0.137368359934'),('0.4','0.066346029004','0.066354949545'),('0.5','0.018378239541','0.018387271589')]
OUT['boundary_classifications']=[]
for ss, low, high in brackets:
    row={'s':ss,'lower':low,'upper':high}
    for tag, val, expect in [('lower',low,'ZERO'),('upper',high,'POSITIVE')]:
        status,t,box=classify(Q(val),Q(ss))
        check(status==expect,'boundary endpoint '+tag+' '+ss)
        row[tag+'_classification']={'status':status,'step':t}
    OUT['boundary_classifications'].append(row)

# Exact freeze example and finite words: reduction must be simultaneous for all
# words, not a different minimizing word for each coordinate or time.
z=(Q(1,4),Q(1,4))
for t in range(1,7):
    z=greedy(z)
    if t<6:
        check(z[1]<b,'no earlier freeze in second example')
check(z[1]>=b and z[0]<a,'exact six-step freeze')
published=Q(61092616455638341346440042635544341488992859375,2372982497830573269370006032025176143104900595712)
check(z[0]/2==published,'published exact margin factor')
OUT['exact_freeze']={'step':6,'margin':pair(published)}
for start in [(Q(1,5),Q(1,5)),(Q(1,4),Q(1,4)),(Q(4,5),Q(4,5)),(Q(1,10),Q(1,2))]:
    gz=start
    levels=[start]
    for t in range(6):
        gz=greedy(gz); levels.append(gz)
    realizing=start
    for t in range(6):
        q=a if f(realizing,a)[0]<=f(realizing,b)[0] else b
        realizing=f(realizing,q)
        check(realizing==levels[t+1],'one word realizes the envelope')
    for word in product((a,b),repeat=6):
        other=start
        for t,q in enumerate(word):
            other=f(other,q)
            check(all(x<=y for x,y in zip(levels[t+1],other)),'finite-word envelope')

# Fair zero example with an independently chosen rational cap.
box=((Q(1,5),Q(1,5)),)*2
for t in range(12):
    box=box_step(box,b)
cap=Q(54,100)
rhi,shi=box[1]
check(shi<cap and 2*rhi/(1-cap/b)<cap-shi,'12-beta fair-zero cap')
OUT['fair_zero_cap']={'beta_steps':12,'cap':str(cap),'r_upper':str(rhi),'s_upper':str(shi),'budget_slack':str(cap-shi-2*rhi/(1-cap/b))}

# Independent reproduction of the scalar fixed-critical enclosure. The proof's
# interval [P-120d^4,P+120d^4] is used, never a rounded critical point.
P=lambda x:C*x*x-Q(625,216)*x**3
lm=lambda x:x-(h+x)*(P(x)+120*x**4)
um=lambda x:x-(h+x)*(P(x)-120*x**4)
x=sp.symbols('x')
symP=sq(C)*x*x-sp.Rational(625,216)*x**3
deriv=sp.expand(sp.diff(x-(sq(h)+x)*(symP+120*x**4),x))
check(sp.expand(deriv-(1-sp.Rational(5,3)*x-sp.Rational(25,9)*x*x-sp.Rational(9743,54)*x**3-600*x**4))==0,'displayed scalar derivative')
check(Q(1)-Q(5,3)/100-Q(25,9)/10000-Q(9743,54)/1000000-Q(600)/100000000>Q(98,100),'scalar derivative lower bound')
ddlo=ddhi=Q(1,100)
OUT['fixed_critical_scalar_enclosures']=[]
display={100:(Q('0.164172987'),Q('0.384487588')),1000:(Q('1.937170395'),Q('2.268571050'))}
for n in range(1,1001):
    ddlo,ddhi=down(lm(ddlo)),up(um(ddhi))
    if n in display:
        rrlo=P(ddlo)-120*ddlo**4
        rrhi=P(ddhi)+120*ddhi**4
        mlo=(rrlo*ddlo/b-250*ddhi**4)/2
        mhi=(rrhi*ddhi/b+250*ddhi**4)/2
        lower,upper=n**3*mlo,n**3*mhi
        # Finer rounding gives a very slightly tighter independent interval.
        # Check containment in the retained interval and retain exact endpoints.
        receipt=json.loads((ROOT/'round_03'/'certified_results.json').read_text())
        old=next(v for v in receipt['fixed_orbit_enclosures'] if v['n']==n)['n_cubed_M']
        oldlo,oldhi=Q(old['lower_fraction']),Q(old['upper_fraction'])
        check(oldlo<=lower<=upper<=oldhi,'independent finer enclosure is within retained scalar interval')
        check(display[n][0]<=oldlo and oldhi<=display[n][1],'outward table rounding')
        OUT['fixed_critical_scalar_enclosures'].append({'n':n,'lower':pair(lower),'upper':pair(upper),'independent_interval_within_retained':True})

# The late exchange on a representative proven critical enclosure, checked
# for all points in a conservative rectangular test mesh as a finite supplement.
exchange=[]
for dd in [Q(1,10),Q(1,100),Q(1,1000)]:
    # The upper bound L*d^2 is enough to keep both alpha applications mixed.
    for frac in [Q(1,10),Q(1,2),Q(9,10)]:
        rr=frac*min(L*dd**2,dd/(h+dd))
        ss=b-dd
        vv=rr+ss-rr*ss
        early=greedy(f((rr,ss),a))
        late=f(f((rr,ss),b),a)
        check(early==(rr*vv/b,rr+vv-rr*vv),'early exchange formula')
        check(late==(rr*ss/b,(rr*ss/b)+vv-(rr*ss/b)*vv),'late exchange formula')
        check(all(x<y for x,y in zip(late,early)),'late exchange coordinate order')
        exchange.append({'d':str(dd),'r':str(rr),'strict_coordinate_order':True})
OUT['late_exchange_checks']=exchange

# Propagate actual protective successors of rigorous critical-input enclosures.
# Lower and upper corners are advanced independently by the isotone map, so
# once the lower corner crosses beta every enclosed trajectory is frozen.
OUT['protective_transfer_boxes']=[]
for rho in [Q(1,100),Q(1,200),Q(1,500),Q(1,1000)]:
    rlow,rhigh=P(rho)-120*rho**4,P(rho)+120*rho**4
    critical=((rlow,b-rho),(rhigh,b-rho))
    protective=box_step(critical,a)
    for steps in range(1,100000):
        if protective[0][1]>=b:
            break
        protective=box_step(protective)
    else:
        raise AssertionError('protective box did not certify freeze')
    rlow_terminal,rhigh_terminal=protective[0][0],protective[1][0]
    epslo,epshi=rlow*rho/b,rhigh*rho/b
    check(rlow_terminal>0,'positive protective terminal box')
    check(epshi-250*rho**4<=rlow_terminal and rhigh_terminal<=epslo+250*rho**4,'independent actual-map transfer estimate')
    OUT['protective_transfer_boxes'].append({'d':str(rho),'protective_plus_greedy_steps_to_certified_freeze':steps,'margin_lower':pair(rlow_terminal/2),'margin_upper':pair(rhigh_terminal/2),'M_over_d3_lower':pair(rlow_terminal/(2*rho**3)),'M_over_d3_upper':pair(rhigh_terminal/(2*rho**3)),'explicit_transfer_bound_verified_for_whole_box':True})
OUT['assertions_passed']=COUNT
OUT['status']='PASS'
OUT['limitations']=['Finite calculations do not prove the continuum basin or asymptotic theorem.','No compilation, Git operation, network access, or prior verifier execution occurred.','Fixed-orbit scalar reproduction goes to n=1000; the 10000/100000 rows are not independently regenerated here.','No claim of historical priority is made or verified.']
(HERE/'reviewer_checks.json').write_text(json.dumps(OUT,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':OUT['status'],'assertions_passed':COUNT,'snapshot_sha256':digest,'output':str(HERE/'reviewer_checks.json')},indent=2))
