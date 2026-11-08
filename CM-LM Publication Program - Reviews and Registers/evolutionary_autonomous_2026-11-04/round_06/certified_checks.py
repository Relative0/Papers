"""New round-06 exact identities and directed periodic-path enclosures."""
from pathlib import Path
from fractions import Fraction as F
import json,time
import sympy as sp
H=Path(__file__).resolve().parent
a,b,h=F(2,5),F(3,5),F(2,5)
A,C,B,L,J=F(5,6),F(25,12),F(125,27),F(25,6),F(25,12)
count=0
def check(x):
 global count
 assert x
 count+=1
def energy(r,d): return r-C*d*d-A*r*d+B*d**3
r,d=sp.symbols('r d')
bb,hh=sp.Rational(3,5),sp.Rational(2,5)
E=lambda r,d:r-sp.Rational(25,12)*d*d-sp.Rational(5,6)*r*d+sp.Rational(125,27)*d**3
dp=d-(hh+d)*r;rp=r*(1-d/bb)
drift=-sp.Rational(125,9)*r*d**3+sp.Rational(5,6)*r*r*d+sp.Rational(275,36)*r*r*d*d+sp.Rational(125,9)*r*r*d**3-sp.Rational(125,27)*(hh+d)**3*r**3
check(sp.expand(E(rp,dp)-E(r,d)-drift)==0)
check(sp.expand(E(r,dp)-E(r,d)-drift-(r*d/bb)*(1-sp.Rational(5,6)*dp))==0)
check(A*L*(1/b+2)==F(1375,108)<13)
check(100+100+17+13<250)
check(F(3)*F(6,5)/b==6)
check(4*(14+2*L+L*L/10)<100)
check(C*J*J+A*L*J+B*J**3/100<17)

BITS=160; Q=1<<BITS
def down(x):return F(x.numerator*Q//x.denominator,Q)
def up(x):return F(-((-x.numerator*Q)//x.denominator),Q)
def P(d):return C*d*d-F(625,216)*d**3
def sl(d):return d-(h+d)*(P(d)+120*d**4)
def su(d):return d-(h+d)*(P(d)-120*d**4)
eta=F(1,100)
# Whole-interval monotonicity/range inequalities, not sampled decisions.
check(1-F(5,3)*eta-F(25,9)*eta**2-F(9743,54)*eta**3-600*eta**4>F(98,100))
check(1-F(5,3)*eta-F(25,9)*eta**2>F(98,100))
check(1-F(5,6)*eta-F(25,27)*eta**2-F(9743,216)*eta**3-120*eta**4>F(99,100))
check(F(5,6)-F(10993,216)*eta**2-120*eta**3>0)
check(2*C-3*F(625,216)*eta-480*eta**2>0)
check(C-F(625,216)*eta-120*eta**2>0)
def display(x,upper=False):
 scale=10**12
 n=-((-x.numerator*scale)//x.denominator) if upper else x.numerator*scale//x.denominator
 return f'{n//scale}.{n%scale:012d}'
def box(lo,hi):return {'lower':str(lo),'upper':str(hi),'lower_decimal':display(lo),'upper_decimal':display(hi,True)}
def qmap(r,s,alpha):
 return (r if alpha else r*min(s/b,F(1))),r+s-r*s

started=time.monotonic();ks=[2,10,100,1000,5000]
dl=du=eta;states={}
for n in range(1,max(ks)):
 dl,du=down(sl(dl)),up(su(du))
 check(0<dl<=du<=eta)
 if n+1 in ks:states[n+1]=(dl,du)
def integer_path(rl,rh,slo,shi,K):
 lo_r=rl.numerator*Q//rl.denominator; hi_r=-((-rh.numerator*Q)//rh.denominator)
 lo_s=slo.numerator*Q//slo.denominator; hi_s=-((-shi.numerator*Q)//shi.denominator)
 step=0; kicks=0
 while 5*lo_s<3*Q and step<5000000:
  alpha=(step%K==0)
  if alpha:kicks+=1
  next_lo_s=((lo_r+lo_s)*Q-lo_r*lo_s)//Q
  next_hi_s=-((-((hi_r+hi_s)*Q-hi_r*hi_s))//Q)
  if not alpha:
   lo_r=lo_r if 5*lo_s>=3*Q else (5*lo_r*lo_s)//(3*Q)
   hi_r=hi_r if 5*hi_s>=3*Q else -((-5*hi_r*hi_s)//(3*Q))
  lo_s,hi_s=next_lo_s,next_hi_s
  step+=1
 return F(lo_r,Q),F(hi_r,Q),5*lo_s>=3*Q,step,kicks
rows=[]
for K in ks:
 dl,du=states[K]; parts=16 if K>=100 else 1
 subrows=[]
 for i in range(parts):
  left=dl+(du-dl)*F(i,parts);right=dl+(du-dl)*F(i+1,parts)
  rl,rh=down(P(left)-120*left**4),up(P(right)+120*right**4)
  slo,shi=b-right,b-left
  check(0<rl<=rh<a<slo<=shi<b)
  initial=(rl,rh,slo,shi)
  rl,rh,escaped,step,kicks=integer_path(rl,rh,slo,shi,K)
  check(escaped and 0<rl<=rh<a)
  subrows.append({'d_range':[str(left),str(right)],'initial_box':[str(x) for x in initial],
    'updates_to_certified_freeze':step,'alpha_updates':kicks,'G_K':box(rl/2,rh/2)})
 low=min(F(row['G_K']['lower']) for row in subrows)
 high=max(F(row['G_K']['upper']) for row in subrows)
 row={'K':K,'critical_pre_first_d':box(dl,du),'subboxes':subrows,
      'G_K':box(low,high),'K_cubed_G_K':box(K**3*low,K**3*high)}
 rows.append(row)
 print('K',K,'K^3 G in',row['K_cubed_G_K']['lower_decimal'],row['K_cubed_G_K']['upper_decimal'],
       'max steps',max(x['updates_to_certified_freeze'] for x in subrows),flush=True)
out={'status':'PASS','assertions':count,'seconds':time.monotonic()-started,'bits':BITS,
     'fixed_initial_state':'d0=1/100, s0=59/100, r0=phi(59/100) exactly implicit',
     'rows':rows,'subdivision_note':'Critical d interval split into covering subintervals; each r(d) box propagated by isotone integer dyadic arithmetic. Avoids losing all critical-graph correlation in a wide single box.','scope':'New identities plus directed periodic trajectories. Initial boxes come from proved critical scalar/cubic enclosures; no rounded point is declared critical. K^3 limit is proved analytically, not fitted. All stopping decisions rational.'}
(H/'certified_results.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS',count,'assertions',flush=True)
