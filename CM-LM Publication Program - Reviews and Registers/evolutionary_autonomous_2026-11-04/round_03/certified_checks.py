"""Exact algebra and directed bounds for one FIXED implicit critical orbit.
Python stdlib only. No floating point is used for certification decisions.
The orbit bounds use the proved cubic enclosure; they are corroboration,
not an independent numerical proof of the asymptotic theorem.
"""
from fractions import Fraction as F
from collections import Counter
from itertools import product
from pathlib import Path
import json

BETA, H = F(3,5), F(2,5)
A, C, B, L, J = F(5,6), F(25,12), F(125,27), F(25,6), F(25,12)
C3 = F(-625,216)
counts = Counter()


def check(group, condition):
    if not condition:
        raise AssertionError(group)
    counts[group] += 1


# Sparse bivariate polynomial arithmetic. Keys are powers of (r,d).
def add(*ps):
    out = {}
    for p in ps:
        for key, value in p.items():
            out[key] = out.get(key,F(0))+value
    return {k:v for k,v in out.items() if v}


def scale(p, a):
    return {k:v*a for k,v in p.items() if v*a}


def mul(p,q):
    out = {}
    for (i,j),a in p.items():
        for (k,l),b in q.items():
            key=(i+k,j+l)
            out[key]=out.get(key,F(0))+a*b
    return {k:v for k,v in out.items() if v}


def power(p,n):
    out={(0,0):F(1)}
    for _ in range(n): out=mul(out,p)
    return out


def energy_poly(r,d):
    return add(r,scale(power(d,2),-C),scale(mul(r,d),-A),scale(power(d,3),B))


def energy(r,d): return r-C*d*d-A*r*d+B*d**3


def low(r,d): return r*(1-d/BETA), d-(H+d)*r


def u(r,s,q):
    if max(r,s)<=q: return r*s/q
    if min(r,s)>=q: return q+(r-q)*(s-q)/(1-q)
    return min(r,s)


def map_q(z,q):
    r,s=z
    return u(r,s,q),r+s-r*s


def greedy(z):
    x,y=map_q(z,H),map_q(z,BETA)
    return min(x[0],y[0]),x[1]


def down(x,bits):
    q=1<<bits
    return F(x.numerator*q//x.denominator,q)


def up(x,bits):
    q=1<<bits
    return F(-((-x.numerator*q)//x.denominator),q)


def display(x,places=9,upper=False):
    q=10**places
    n=-((-x.numerator*q)//x.denominator) if upper else x.numerator*q//x.denominator
    return str(n//q)+'.'+str(n%q).zfill(places)


def bracket(lo,hi):
    assert lo<=hi
    return {'lower_fraction':str(lo),'upper_fraction':str(hi),
            'lower_decimal':display(lo),'upper_decimal':display(hi,upper=True)}


def p(d): return C*d*d+C3*d**3


def scalar_lower(d): return d-(H+d)*(p(d)+120*d**4)


def scalar_upper(d): return d-(H+d)*(p(d)-120*d**4)


def run():
    rpoly={(1,0):F(1)}; dpoly={(0,1):F(1)}; one={(0,0):F(1)}
    rp=mul(rpoly,add(one,scale(dpoly,-1/BETA)))
    dp=add(dpoly,scale(mul(add({(0,0):H},dpoly),rpoly),-1))
    drift=add(energy_poly(rp,dp),scale(energy_poly(rpoly,dpoly),-1))
    rhs=add({(1,3):-3*B,(2,1):A,(2,2):F(275,36),(2,3):3*B},
            scale(mul(power(add({(0,0):H},dpoly),3),power(rpoly,3)),-B))
    check('exact_polynomial_identity',drift==rhs)
    check('weighted_degree_cancellation',all(2*i+j>=5 for i,j in drift))
    for rho in (F(1,10),F(1,20),F(1,100)):
        for i,j in product(range(1,9),repeat=2):
            r,d=L*rho*rho*F(i,8),rho*F(j,8)
            rp,dp=low(r,d)
            bound=14*r*d**3+2*r*r*d+r**3
            check('drift_bound_sensitive_domain',abs(energy(rp,dp)-energy(r,d))<=bound)
            if dp<=0:
                check('overshoot',-dp<=J*rho*rho)
    check('explicit_constants',4*(14+2*L+L*L/10)<100)
    check('explicit_constants',100+L/(2*BETA**2)<106)
    check('explicit_constants',C*J*J+A*L*J+B*J**3/100<17)
    check('explicit_constants',(100+A*abs(C3))/(1-A/10)<120)
    check('explicit_constants',106+100+17<250)
    check('explicit_constants',(1+J/10)/H<4)
    check('cubic_coefficient',A*C-B==C3)
    aa=H*C; bb=C+H*C3; reciprocal_b=aa*aa+bb
    dlog=-reciprocal_b/aa**3
    check('reciprocal_coefficients',(aa,bb,reciprocal_b,dlog)==
          (F(5,6),F(25,27),F(175,108),F(-14,5)))
    pref=C/(2*BETA)
    check('margin_leading_coefficient',pref/aa**3==3)
    check('margin_log_coefficient',pref*3*dlog/aa**2==-21)

    for r,s in product((F(1,10000),F(1,1000),F(1,100)),(F(1,2),F(11,20),F(59,100))):
        v=r+s-r*s
        if v<BETA:
            earlier=greedy(map_q((r,s),H))
            later=map_q(map_q((r,s),BETA),H)
            check('late_exchange',all(a<b for a,b in zip(later,earlier)))

    # Coefficient bounds prove monotonicity on the WHOLE [0,eta], not a grid.
    eta=F(1,100)
    lower_derivative_bound=1-F(5,3)*eta-F(25,9)*eta**2-F(9743,54)*eta**3-600*eta**4
    upper_derivative_bound=1-F(5,3)*eta-F(25,9)*eta**2
    check('scalar_envelope_monotonicity',lower_derivative_bound>F(98,100))
    check('scalar_envelope_monotonicity',upper_derivative_bound>F(98,100))
    check('scalar_envelope_range',1-F(5,6)*eta-F(25,27)*eta**2-F(9743,216)*eta**3-120*eta**4>F(99,100))
    check('scalar_envelope_range',F(5,6)-F(10993,216)*eta**2-120*eta**3>0)
    check('boundary_envelope_monotonicity',2*C+3*C3*eta-480*eta**2>0)
    check('boundary_envelope_positive',C+C3*eta-120*eta**2>0)

    # One fixed critical state: s0=59/100, r0=phi(59/100).
    # Only d0 is supplied numerically; r0 is never rounded onto the boundary.
    bits=144
    # Keep the rational initial point exact: upward rounding eta would place
    # the first evaluation just outside the certified [0,eta] domain.
    dl=du=eta
    samples=[]
    milestones={100,1000,10000,100000}
    for n in range(1,max(milestones)+1):
        dl=down(scalar_lower(dl),bits)
        du=up(scalar_upper(du),bits)
        assert 0<dl<=du<=eta
        if n in milestones:
            rl=p(dl)-120*dl**4
            ru=p(du)+120*du**4
            mlo=max(F(0),(rl*dl/BETA-250*du**4)/2)
            mhi=(ru*du/BETA+250*du**4)/2
            row={'n':n,'d':bracket(dl,du),'n_d':bracket(n*dl,n*du),
                 'n_squared_r':bracket(n*n*rl,n*n*ru),
                 'n_cubed_M':bracket(n**3*mlo,n**3*mhi)}
            samples.append(row)
            check('fixed_critical_orbit_enclosure',rl>0 and mlo<=mhi)
            print('n=',n,' n^3 M in',row['n_cubed_M']['lower_decimal'],
                  row['n_cubed_M']['upper_decimal'],flush=True)
    out={'status':'PASS','assertions':sum(counts.values()),'groups':dict(counts),
         'drift_polynomial':{str(k):str(v) for k,v in sorted(drift.items())},
         'fixed_initial_state':{'d0':'1/100','s0':'59/100','r0':'phi(59/100), exact implicit critical value',
                                'original_y0':'159/200','original_x0':'(1+phi(59/100))/2'},
         'directed_precision_bits':bits,'fixed_orbit_enclosures':samples,
         'method':'Monotone scalar lower/upper recurrence from proved cubic graph enclosure, with outward dyadic rounding.',
         'limits':'These enclosures use the proved energy/transfer bounds. They do not estimate an exponent from plots or prove the logarithmic coefficient numerically. No floating point certification decisions.'}
    Path(__file__).with_name('certified_results.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print('PASS',out['assertions'],'checks',flush=True)


if __name__=='__main__': run()
