"""Bounded roadmap calculations; never imports or executes preserved audit code.

Exact symbolic identities and rational, outward-rounded critical brackets.
The finite grid does not prove a maximum or a phase diagram.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json
import re
import sympy as sp

HERE = Path(__file__).resolve().parent
BASE = Path(r'C:\Users\brian\Documents\Codex\2026-11-04\task-3\novelty_2026-11-04')
r, s, a, beta = sp.symbols('r s a beta', positive=True)
h = 1-beta
den = r*s+beta*(1-r-s)
threshold = h*r*s/den
ua = a+(r-a)*(s-a)/(1-a)
ub = r*s/beta
assert sp.factor(ua-ub-den*(a-threshold)/(beta*(1-a))) == 0
assert sp.factor(sp.diff(threshold, r)-h*beta*s*(1-s)/den**2) == 0
x = sp.symbols('x', positive=True)
diag = threshold.subs({r:x/2, s:x/2})
assert sp.factor(diag.subs(x,beta)-beta*h/(4-3*beta)) == 0
assert sp.factor(sp.diff(diag,x)-4*beta*h*x*(2-x)/(x*x+4*beta*(1-x))**2) == 0

# A second local model, r'=r(1-a d^2), d'=d-b r.
d, b = sp.symbols('d b', positive=True)
energy = lambda rr,dd: rr-a*dd**3/(3*b)-a*rr*dd**2/2+a*a*dd**5/(10*b)
drift = sp.Poly(sp.expand(energy(r*(1-a*d*d),d-b*r)-energy(r,d)),r,d)
assert all(3*rr+dd >= 9 for (rr,dd),coeff in drift.terms())

original = (BASE/'inputs/evolutionary/manuscript.tex').read_text(encoding='utf-8')
working = (BASE/'working_drafts/evolutionary/manuscript.tex').read_text(encoding='utf-8')
blocks = re.compile(r'\\begin\{(theorem|lemma|proposition|proof)\}.*?\\end\{\1\}',re.S)
assert [m.group(0) for m in blocks.finditer(original)] == [m.group(0) for m in blocks.finditer(working)]
assert re.findall(r'\\\[.*?\\\]',original,re.S) == re.findall(r'\\\[.*?\\\]',working,re.S)

BITS = 112
SCALE = 1 << BITS
def rnd(n,den,up):
    return -((-n)//den) if up else n//den
def units(value,up):
    return rnd(value.numerator*SCALE,value.denominator,up)
def step(z,q,up):
    rr,ss=z
    p,t=q.numerator,q.denominator
    if max(z)*t <= p*SCALE:
        u=rnd(t*rr*ss,p*SCALE,up)
    elif min(z)*t >= p*SCALE:
        u=rnd(p*(t-p)*SCALE*SCALE+(t*rr-p*SCALE)*(t*ss-p*SCALE),t*(t-p)*SCALE,up)
    else:
        u=min(z)
    return u,rnd((rr+ss)*SCALE-rr*ss,SCALE,up)
def classify(rr,ss,q,limit=12000):
    lo=(units(rr,False),units(ss,False))
    hi=(units(rr,True),units(ss,True))
    p,t=q.numerator,q.denominator
    for n in range(limit+1):
        if lo[1]*t >= p*SCALE:
            return 'positive',n
        dn=p*SCALE-t*hi[1]
        if dn>0 and 2*p*t*hi[0]*(SCALE-hi[1]) < dn*dn:
            return 'zero',n
        lo=step(lo,q,False)
        hi=step(hi,q,True)
    return 'unresolved',limit
def astar(rr,ss,q):
    return (1-q)*rr*ss/(rr*ss+q*(1-rr-ss))
def record_interval(lo,hi):
    return {'exact':[str(lo),str(hi)],'decimal_approx':[float(lo),float(hi)]}

rows=[]
for q in [F(1,10),F(3,5),F(9,10)]:
    for k in range(1,10):
        ss=q*k/10
        dd=q-ss
        lo=dd*dd/(2*q*(1-ss))
        hi=2*lo
        resolved=0
        for _ in range(16):
            mid=(lo+hi)/2
            kind,n=classify(mid,ss,q)
            if kind=='unresolved':
                break
            resolved+=1
            if kind=='zero': lo=mid
            else: hi=mid
        rows.append({'beta':str(q),'s':str(ss),'critical_r':record_interval(lo,hi),
                     'a_star':record_interval(astar(lo,ss,q),astar(hi,ss,q)),
                     'resolved_bisections':resolved})
    lo,hi=F(0),q/2
    for _ in range(17):
        mid=(lo+hi)/2
        kind,n=classify(mid,mid,q)
        if kind=='unresolved': break
        if kind=='zero':lo=mid
        else:hi=mid
    rows.append({'beta':str(q),'diagonal_critical':record_interval(lo,hi),
                 'diagonal_a_star':record_interval(astar(lo,lo,q),astar(hi,hi,q))})

result={'status':'PASS','purpose':'Roadmap feasibility only; not a full proof audit.',
        'symbolic_identities':['first-switch threshold','threshold coordinate monotonicity',
                               'triangle sufficient bound','p=2 energy drift weighted order >=9'],
        'preserved_source_sha256':hashlib.sha256((BASE/'inputs/evolutionary/manuscript.tex').read_bytes()).hexdigest(),
        'working_source_sha256':hashlib.sha256((BASE/'working_drafts/evolutionary/manuscript.tex').read_bytes()).hexdigest(),
        'theorem_proof_blocks_equal':True,'display_formulas_equal':True,
        'critical_brackets':rows,
        'limitations':['No finite grid proves the maximum of a_star on the critical graph.',
                      'No approximate point is asserted exactly critical.',
                      'No historical audit, compiler, assembly script or Git operation was run.']}
(HERE/'roadmap_checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print('PASS: exact symbolic identities; preserved theorem/formula equality; 112-bit rational brackets.')
for q in ['1/10','3/5','9/10']:
    samples=[z for z in rows if z['beta']==q and 'a_star' in z]
    best=max(samples,key=lambda z:z['a_star']['decimal_approx'][0])
    diagonal=next(z for z in rows if z['beta']==q and 'diagonal_a_star' in z)
    print(q,'sample maximum near s=',best['s'],'a*=',best['a_star']['decimal_approx'],
          'diagonal a*=',diagonal['diagonal_a_star']['decimal_approx'])
