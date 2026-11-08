"""Independent exact symbolic checks of the actual round-06 authored note."""
import sympy as sp
import json

Q = sp.Rational
r, d = sp.symbols('r d')
beta, h = Q(3, 5), Q(2, 5)
C, J, L, a, b = Q(25, 12), Q(25, 12), Q(25, 6), Q(5, 6), Q(125, 27)


def E(x, y):
    return x-C*y*y-a*x*y+b*y**3


rp, dp = r*(1-d/beta), d-(h+d)*r
drift = -3*b*r*d**3+a*r*r*d+Q(275, 36)*r*r*d*d+3*b*r*r*d**3-b*(h+d)**3*r**3
checks = [
    sp.expand(E(rp, dp)-E(r, d)-drift) == 0,
    sp.expand(E(r, dp)-E(rp, dp)-(r*d/beta)*(1-a*dp)) == 0,
    4*(14+2*L+L*L/10) == Q(1733, 18),
    Q(1733, 18) < 100,
    C*J*J+a*L*J+b*J**3/100 == Q(3115625, 186624),
    Q(3115625, 186624) < 17,
    a*L*(1/beta+2) == Q(1375, 108),
    Q(1375, 108) < 13,
    100+100+17+13 < 250,
    (h+Q(1, 10))*L == J,
]
assert all(checks)
print(json.dumps({'symbolic_checks_passed': len(checks),
                  'sympy_version': sp.__version__}, indent=2))
