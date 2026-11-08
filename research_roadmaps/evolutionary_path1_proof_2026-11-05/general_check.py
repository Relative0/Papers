"""Reproduce the general weighted Taylor cancellation, no historical imports."""
import sympy as S
from pathlib import Path
import json
r,d=S.symbols('r d')
a,b,c,e,u,v,j,k=S.symbols('a b c e u v j k', nonzero=True)
unknown=S.symbols('k2 k3 v3 v4 v5 v6')
k2,k3,v3,v4,v5,v6=unknown
f=a*d**2+c*d**3+u*d**4+v*d**5
g=b+e*d+j*d**2+k*d**3
def trunc(z):
    return S.Add(*(coef*r**i*d**q for (i,q),coef in S.Poly(S.expand(z),r,d).terms() if 3*i+q<=8))
rp=r*(1-f); dp=d-g*r
z=trunc(rp-r)
for coef,rr,power in [(k2,True,2),(k3,True,3),(v3,False,3),(v4,False,4),(v5,False,5),(v6,False,6)]:
    q=trunc(dp**power)
    z+=coef*trunc((rp if rr else 1)*q-(r if rr else 1)*d**power)
sol=S.solve(S.Poly(S.expand(z),r,d).coeffs(),unknown,dict=True)[0]
assert S.simplify(z.subs(sol))==0
out={'status':'PASS','coefficients':{str(q):str(S.factor(w)) for q,w in sol.items()},
     'scope':'arbitrary f jet through order 5 and g jet through order 3; baseline drift weight >=9'}
Path(__file__).with_name('general_jet_check.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS: all drift coefficients of weight <=8 vanish for general jets.')
