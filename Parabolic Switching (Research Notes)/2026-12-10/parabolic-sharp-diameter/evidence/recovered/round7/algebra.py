"""Build invariant polynomials by monomial matching; certify the full-map defects."""
import sympy as S
from sympy.polys.rings import ring
from math import factorial
from fractions import Fraction as F
import json
u,v,h = S.symbols("u v h")
du= -2*h*v + 3*h**2*v*u**2 - 3*h**3*v*u**4 + h**4*v*u**6
dv= -3*h*v*u**2 + 3*h**2*v*u**4 - h**3*v*u**6
# Differentiate along the exact pair displacement (Taylor expansion about its prestate).
def jet(p,n):
    total=0
    for i in range(n+1):
        for j in range(n-i+1):
            if i+j==0: continue
            delta=S.diff(p,u,i,v,j)
            if delta==0: continue
            term=S.Poly(du**i * dv**j,h).nth(n)
            total+=delta*term/S.Integer(factorial(i)*factorial(j))
    return S.expand(total)
parts=[v-u**3/2]
for order in (1,2,3):
    wt=3+2*order
    basis=[u**(wt-3*j)*v**j for j in range((wt-1)//3+1)]
    unknown=S.symbols("c:"+str(len(basis)))
    candidate=sum(c*b for c,b in zip(unknown,basis))
    equation=jet(candidate,1)+sum(jet(p,order+1-i) for i,p in enumerate(parts))
    sol,=S.solve(S.Poly(equation,u,v).coeffs(),unknown,dict=True)
    parts.append(candidate.subs(sol))
R,H,A,B=ring("h,u,v",S.QQ)
k=(1-H*A*A)**3
U=A-H*B*(1+k)
V=B*k
def lift(expr,a,b):
    return sum(R(c)*a**i*b**j for (i,j),c in S.Poly(expr,u,v).terms())
def bound(order):
    D=sum(H**i*(lift(p,U,V)-lift(p,A,B)) for i,p in enumerate(parts[:order+1]))
    assert all(t>=order+2 and j>=1 for t,i,j in D)
    return sum(F(str(abs(c)))*F(1,256)**(t-order-2) for (t,i,j),c in D.items())
b2,b3=bound(2),bound(3)
assert b2<21
# Uniform signed endpoint errors for the second-order corrected invariant.
K=parts[2]
end=4+6+F(48,5)*F(1,256)**3+2*sum(F(str(abs(c))) for c in S.Poly(K/u,u,v).coeffs())
assert end<F(29,2) and ((1+F(2,256))*b2+end)/2<18
m=[p.subs({u:1,v:1})/2 for p in parts]
hg=sum(c*h**i*(1-(1-h)**(3+2*i)) for i,c in enumerate(m[:3]))
poly=S.Poly(hg,h)
assert poly.nth(1)==S.Rational(3,4) and poly.nth(2)==-S.Rational(15,4)
assert sum(F(str(abs(c)))*F(1,256)**(i-3) for (i,),c in poly.terms() if i>=3)<7
assert poly.nth(3)==S.Rational(215,32)
# Verify clock cancellation independently of the phase argument.
v0=(1+u**3)/2
v1=parts[1].subs({u:1,v:1})-parts[1].subs(v,v0)
a=2*v0
b=3*u**2*v0-2*v1
clock1=S.cancel(b/a**2-S.diff(a,u)/(2*a))
assert S.cancel(b/a+a**2*S.diff(1/a,u)/2-a*clock1)==0
def integrand(x): return 1/(1+x**3)
lo=sum(integrand(F(i,8)) for i in range(1,9))/8
hi=sum(integrand(F(i,8)) for i in range(8))/8
assert F(3,4)<lo<hi<F(7,8)
print(json.dumps(dict(invariant=list(map(str,parts)),start_coefficients=list(map(str,m)),
                      seventh_defect_bound=str(b2),ninth_defect_bound=str(b3),
                      single_margin_error=18,gap_error=43,clock1_derivative=str(clock1),
                      T_bounds=[str(lo),str(hi)],polynomial_gap_ninth="215/32"),indent=2))

