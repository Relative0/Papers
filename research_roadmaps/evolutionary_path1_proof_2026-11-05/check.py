from pathlib import Path
import json, hashlib
import sympy as S
R,D,t=S.symbols('r d t')
a,b,c,e=S.symbols('a b c e', nonzero=True)
f=a*D**2+c*D**3
g=b+e*D
names=S.symbols('k2 k3 v3 v4 v5 v6')
k2,k3,v3,v4,v5,v6=names
E=R+k2*R*D**2+k3*R*D**3+v3*D**3+v4*D**4+v5*D**5+v6*D**6
rp=R*(1-f); dp=D-g*R
delta=S.Poly(S.expand(E.subs({R:rp,D:dp}, simultaneous=True)-E),R,D)
equations=[coef for (i,j),coef in delta.terms() if 3*i+j<=8]
sol=S.solve(equations,names,dict=True)[0]
energy=S.factor(E.subs(sol))
drift=S.Poly(S.expand(energy.subs({R:rp,D:dp}, simultaneous=True)-energy),R,D)
assert all(3*i+j>=9 for (i,j),coef in drift.terms())
exact=R-a*D**3/(3*b)-a*R*D**2/2+a*a*D**5/(10*b)
assert S.simplify(energy.subs({c:0,e:0})-exact)==0
# Intervention difference is exact because E is affine in r.
kick=S.expand(energy.subs({R:R,D:dp}, simultaneous=True)-energy.subs({R:rp,D:dp}, simultaneous=True))
assert S.simplify(kick-R*f*(1+sol[k2]*dp**2+sol[k3]*dp**3))==0
base=Path(r'C:\Users\brian\Documents\Codex\2026-11-04\task-3\novelty_2026-11-04')
hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [base/'inputs/evolutionary/manuscript.tex',base/'working_drafts/evolutionary/manuscript.tex']}
assert list(hashes.values())==['930809d91bf5b7640c31b41a62a2878bb47520184fbe0cc0936d4aadedadfb98','0922c0db63b6382a6e61d15141e45bfc8c4138019803934df50a64940a32c7a6']
result={'status':'PASS','coefficients':{str(k):str(S.factor(v)) for k,v in sol.items()},'minimum_drift_weight':min(3*i+j for (i,j),coef in drift.terms()),'kick_identity':True,'preserved_hashes':hashes,'limits':'Symbolic identities, not a machine proof of the continuum argument.'}
Path(__file__).with_name('checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
