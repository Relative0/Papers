"""Independent integer polynomial expansion, without a CAS or derived JSON input."""
from fractions import Fraction as F
from collections import defaultdict
from functools import reduce
from operator import mul
import json

# Exponent triples denote (h,u,v). All polynomials in this calculation
# have integer coefficients after the invariant is scaled by 560.
class Poly(dict):
    @staticmethod
    def wrap(x):
        return x if isinstance(x,Poly) else Poly({(0,0,0):x})
    def __add__(self, other):
        out=defaultdict(int,self)
        for mon,c in self.wrap(other).items(): out[mon]+=c
        return Poly({m:c for m,c in out.items() if c})
    __radd__=__add__
    def __mul__(self, other):
        out=defaultdict(int)
        for a,x in self.items():
            for b,y in self.wrap(other).items():
                out[tuple(p+q for p,q in zip(a,b))]+=x*y
        return Poly({m:c for m,c in out.items() if c})
    __rmul__=__mul__
    def __sub__(self, other):
        return self+(-1)*self.wrap(other)
    def __rsub__(self, other):
        return self.wrap(other)+(-1)*self
    def __pow__(self, n):
        return reduce(mul,[self]*n,self.wrap(1))

h=Poly({(1,0,0):1}); u=Poly({(0,1,0):1}); v=Poly({(0,0,1):1})
def invariant(a,b):
    return (560*b-280*a**3 + h*(168*a**5-840*a**2*b)
            +h**2*(5*a**7+630*a**4*b-560*a*b**2))
# Apply the individual updates in time order.
b_after_B=v*(1-h*u*u)**3
u_after_B=u-h*v
exit_deficit=u_after_B-h*b_after_B
res=invariant(exit_deficit,b_after_B)-invariant(u,v)
assert len(res)==93 and all(p>=4 and j>=1 for p,i,j in res)
c=sum(F(abs(k),560)*F(1,256)**(p-4) for (p,i,j),k in res.items())
# Simpler independent rounded constants for the same error bounds.
assert c<21
assert 4+6+F(48,5)/256**3+2*(F(1,112)+F(9,8)+1)<F(29,2)
assert ((1+F(2,256))*21+F(29,2))/2 < 18
# Independently expand m(d)-m(x), using the known seventh coefficient.
def m_poly(a):
    return 280*a**3-672*a**5+75*a**7  # 1120 times m_poly
diff=m_poly(u)-m_poly(u-u**3)-840*u**5+4200*u**7
assert all(i>=9 for p,i,j in diff)
c_diff=sum(F(abs(k),1120)*F(1,16)**(i-9) for (p,i,j),k in diff.items())
assert 36+c_diff<43
def third(a,b):
    return (3*invariant(a,b)+h**3*(-245*a**9+945*a**6*b+1680*a**3*b*b))
res3=third(exit_deficit,b_after_B)-third(u,v)
assert all(p>=5 and j>=1 for p,i,j in res3)
c3=sum(F(abs(k),1680)*F(1,256)**(p-5) for (p,i,j),k in res3.items())
assert c3<24
# Independent integral bounds by composite monotone rectangles (32 subintervals).
N=32
tlo=sum(F(N**3,N**3+i**3) for i in range(1,N+1))/N
thi=tlo+(1-F(1,2))/N
dl,dh=2*tlo-1,2*thi-1
assert F(1,2)<dl<dh<F(3,4)
def phase_value(w): return w*(w-F(1,2))*(w-1)/2
# Two attainable starting overshoot phases. For the first, shifted F is
# negative; for the second it is positive. Use rational guards on both intervals.
assert F(1,2)<1+F(1,4)-dh<=1+F(1,4)-dl<F(3,4)
assert 0<F(3,4)-dh<=F(3,4)-dl<F(1,4)
assert phase_value(F(1,4))==-phase_value(F(3,4))==F(3,128)
# Confirm exact hit classifications independently at the local B/A switch.
hh=F(1,256); vv=F(1,2)
for eps,expected in [(F(-1,2**30),"B"),(F(0),"B"),(F(1,2**30),"A")]:
    uu=hh*vv+eps
    gain=(1-hh*uu**2)**3
    mid=uu-hh*vv; end=mid-hh*vv*gain
    phase="B" if mid<=0 else "A" if end<=0 else "continue"
    assert phase==expected and end<=0
    assert ((-end/hh)>=vv*gain)==(phase=="B")
print(json.dumps(dict(order2_bound=str(c),order3_bound=str(c3),halfstep_switch=["B","B","A"],
                      seventh="-15/4",uniform_error=43,ninth_center="215/32",
                      limit1_strict_upper="1717/256",limit2_strict_lower="1723/256"),indent=2))

