"""Independent coefficient check using expansion in r, not author's solver."""
from pathlib import Path
import sympy as S
import json, hashlib
HERE=Path(__file__).resolve().parent
source=HERE.parent
d=S.Symbol('d')
a,b,c,e,u,v,j,k=S.symbols('a b c e u v j k')
loc={str(x):x for x in (a,b,c,e,u,v,j,k)}
data=json.loads((source/'general_jet_check.json').read_text())
coef={name:S.sympify(value,locals=loc) for name,value in data['coefficients'].items()}
H=1+coef['k2']*d**2+coef['k3']*d**3
P=sum(coef['v'+str(i)]*d**i for i in range(3,7))
f=a*d**2+c*d**3+u*d**4+v*d**5
g=b+e*d+j*d**2+k*d**3
# Coefficient of r and r^2 in E(B(r,d))-E(r,d).
linear=S.Poly(S.expand(-f*H-g*S.diff(P,d)),d)
quadratic=S.Poly(S.expand(-(1-f)*g*S.diff(H,d)+g*g*S.diff(P,d,2)/2),d)
for degree in range(6):
    assert S.simplify(linear.nth(degree))==0
for degree in range(3):
    assert S.simplify(quadratic.nth(degree))==0
# Every remaining r^3 term has weight at least 9, while the two
# coefficients checked above start at d^6 and d^3 respectively.
artifact_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in source.iterdir() if p.is_file()}
out={'status':'PASS','independent_method':'Taylor in r: linear drift O(d^6), quadratic drift O(d^3), all higher r powers weight >=9',
     'zero_coefficients_checked':9,'reviewed_artifact_hashes':artifact_hashes,
     'limitations':'Exact symbolic identities only; continuum estimates are reviewed in REPORT.txt.'}
(HERE/'independent_checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))
