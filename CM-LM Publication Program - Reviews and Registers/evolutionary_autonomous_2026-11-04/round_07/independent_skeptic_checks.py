"""Independent exact checks; Python 3.10 + SymPy 1.14, no external inputs.

The implicit critical input is bracketed, never replaced by a rounded point.
All state bounds use monotonicity and outward dyadic rounding.
"""
from fractions import Fraction as F
import sympy as S

assertions = 0
def check(condition):
    global assertions
    assert condition
    assertions += 1

r, d, b, h = S.symbols('r d b h')
C = 1 / (2*b*h)
A = 1 / (2*b)
B = (2*b+h) / (6*b*b*h*h)
Q = (3*b+h) / (2*b*b*h)
def E(r, d):
    return r-C*d*d-A*r*d+B*d**3
drift = -3*B*r*d**3+A*r*r*d+Q*r*r*d*d+3*B*r*r*d**3-B*(h+d)**3*r**3
check(S.expand(E(r*(1-d/b), d-(h+d)*r)-E(r,d)-drift) == 0)
check(S.simplify(A*C-B+(4*b-h)/(12*b*b*h*h)) == 0)
check(S.simplify(-h*(A*C-B)-C+(2*b+h)/(12*b*b*h)) == 0)
print('General symbolic energy, cubic graph and scalar recurrence: PASS')

beta, alpha = F(3,5), F(1,100)
scale = 2**80
def floor_dyadic(x):
    return F((x.numerator*scale)//x.denominator, scale)
def ceil_dyadic(x):
    return -floor_dyadic(-x)
def step(r,s,q,up):
    if max(r,s) <= q:
        u = r*s/q
    elif min(r,s) >= q:
        u = q+(r-q)*(s-q)/(1-q)
    else:
        u = min(r,s)
    v = r+s-r*s
    rnd = ceil_dyadic if up else floor_dyadic
    check(rnd(u)>=u if up else rnd(u)<=u)
    check(rnd(v)>=v if up else rnd(v)<=v)
    return rnd(u),rnd(v)
def zero_certificate(r,s):
    return s<beta and r<=(beta-s)**2/(2*beta*(1-s))

# Independent wide critical bracket at s0=1/5.
rr,ss=F(11,50),F(1,5)
for _ in range(3):
    rr,ss=step(rr,ss,beta,True)
check(zero_certificate(rr,ss))
print('Lower critical bracket 11/50: zero certificate after 3 beta updates')
rr,ss=F(6,25),F(1,5)
for _ in range(23):
    rr,ss=step(rr,ss,beta,False)
check(ss>=beta)
print('Upper critical bracket 6/25: positive certificate after 23 beta updates')

# On the entire critical box first alpha gives strictly less r than beta.
x=S.symbols('x')
gap=S.factor(x*S.Rational(1,5)/S.Rational(3,5) -
    (S.Rational(1,100)+(x-S.Rational(1,100))*S.Rational(19,100)/S.Rational(99,100)))
check(gap.subs(x,S.Rational(11,50))>0)
check(gap.subs(x,S.Rational(6,25))>0)
check(S.degree(gap,x)==1)
print('beta-minus-alpha first-coordinate gap:',gap)

# Stronger: the actual K=2 schedule (alpha beta)^infinity is zero margin.
# Upper-corner propagation bounds every input in the certified critical box.
rr,ss=F(6,25),F(1,5)
for n in range(30):
    rr,ss=step(rr,ss,alpha if n%2==0 else beta,True)
cap=F(11,20)
budget=2*rr/(1-cap/beta)
headroom=cap-ss
check(rr<alpha)
check(ss<cap<beta)
check(budget<headroom)
print('After 15 alpha-beta pairs, certified upper r =',rr)
print('After 15 alpha-beta pairs, certified upper s =',ss)
print('cap =',cap)
print('pairwise total-rise budget =',budget)
print('headroom =',headroom)
print('strict budget slack =',headroom-budget)
print('Certified: exact critical start, (alpha beta)^infinity, zero margin, K=2')
print('Assertions passed:',assertions)
