"""Exact checks of two identities and a strict-orbit positive control."""
import sympy as s
from fractions import Fraction

u, h, v = s.symbols("u h v", real=True)
P1 = 3*u**5/10 - 3*u**2*v/2
P2 = u**7/112 + 9*u**4*v/8 - u*v**2
P3 = -7*u**9/48 + 9*u**6*v/16 + u**3*v**2
v0 = (1+u**3)/2
v1 = P1.subs({u: 1, v: 1}) - P1.subs(v, v0)
a = 2*v0
b = 3*u**2*v0 - 2*v1
correction = s.cancel(b/a**2 - s.diff(a,u)/(2*a))
primitive_without_L = (4*u+1)/(5*(1+u**3)) - s.Rational(3,10)*s.log(1+u**3)
assert s.cancel(correction-s.diff(primitive_without_L,u)-s.Rational(8,5)/a)==0
offset = s.cancel(primitive_without_L.subs(u,1)-primitive_without_L.subs(u,0))
assert offset == s.Rational(3,10)-s.Rational(3,10)*s.log(2)

w, D = s.symbols("w D")
I = v-u**3/2+h*P1+h**2*P2+h**3*P3
end_error = s.Poly(s.expand(I.subs(u,-h*w)-v),h)
assert s.expand(end_error.nth(3) - w*(-2*v+w)*(-v+w)/2) == 0
assert end_error.nth(4)==end_error.nth(5)==0
def F(x):
    return x*(x-s.Rational(1,2))*(x-1)/2
delta = s.Poly(s.expand((F(w+1-D)-F(w))/2),w)
assert delta.nth(2)==s.Rational(3,4)*(1-D)
assert s.cancel(-delta.nth(1)/(2*delta.nth(2))-D/2)==0
assert F(0)==F(1)==0 and s.diff(F(w),w).subs(w,0)==s.diff(F(w),w).subs(w,1)

# For paired zero gaps four, the first-zero tail and its predecessor
# have limit positions a-4^-5 and (1+a-4^-5)/4.
a0 = Fraction(1,12)
first_zero = a0 - Fraction(1,4**5)
previous = (1+first_zero)/4
assert (first_zero, previous)==(Fraction(253,3072),Fraction(3325,12288))
print("PASS exact clock primitive, signed endpoint polynomial, periodic gluing, phase quadratic and paired-zero control")
