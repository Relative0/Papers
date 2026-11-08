"""Exact robust two-reference frontier and bounded rational LP certificates.
Normal run uses scipy for candidate discovery; --verify uses standard library.
"""
from fractions import Fraction as F
from pathlib import Path
import json,sys,hashlib
ROOT=Path(__file__).resolve().parent
def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))
def problem(T,gamma=None):
    # Variables b,c,u,v,q1,q2,g. Conditional on current U.
    A=[];B=[]
    def row(vals,b=0):A.append(list(map(F,vals)));B.append(F(b))
    row([1,0,0,0,1,0,0],1)
    row([0,1,0,0,-1,1,0])
    row([0,0,1,0,0,-1,0]);row([0,0,0,1,0,-1,0])
    for t in (F(0),T):
        a=F(3,5)+2*t;d=1-a
        row([F(2,5),F(1,10),t-a/10,d*F(2,5),0,0,0])
        row([-1,-1,-a,-d,0,0,1])
    objective=list(map(F,[0,0,0,0,1,1,0] if gamma is not None else [0,0,0,0,0,0,-1]))
    E=[[F(0)]*6+[F(1)]] if gamma is not None else []
    return dict(A=A,B=B,E=E,D=[gamma] if gamma is not None else [],c=objective)
def verify(p,c):
    x,y,z=c['x'],c['y'],c['z']
    assert len(x)==7 and len(y)==8 and len(z)==len(p['E'])
    assert all(v>=0 for v in x) and all(v<=0 for v in y)
    assert all(dot(a,x)<=b for a,b in zip(p['A'],p['B']))
    assert all(dot(a,x)==b for a,b in zip(p['E'],p['D']))
    reduced=[p['c'][i]-sum(a[i]*v for a,v in zip(p['A'],y))-sum(a[i]*v for a,v in zip(p['E'],z)) for i in range(7)]
    assert all(v>=0 for v in reduced)
    value=dot(p['c'],x)
    assert value==dot(p['B'],y)+dot(p['D'],z)
    return value
def solve(p):
    from scipy.optimize import linprog
    res=linprog(list(map(float,p['c'])),A_ub=[[float(v) for v in a] for a in p['A']],b_ub=list(map(float,p['B'])),
                A_eq=[[float(v) for v in a] for a in p['E']] or None,b_eq=list(map(float,p['D'])) or None,method='highs')
    assert res.success,res.message
    c={k:[F(float(v)).limit_denominator(10000000) for v in seq] for k,seq in
       [('x',res.x),('y',res.ineqlin.marginals),('z',res.eqlin.marginals)]}
    return c,verify(p,c)
def attaining(T,gamma,t):
    K=F(3,5)-8*T;M=1+K;L=F(3,5)+K
    q1=M*gamma/L;q2=gamma/L;c=K*gamma/L
    cov=c+(F(3,5)+2*t)*q2;err=c/5+t*q2
    return {'q1':q1,'q2':q2,'coverage':cov,'error_mass':err,'risk':err/cov if cov else None,
            'references':q1+q2,'sensing_cost':F(3,100)+F(2,25)*(q1+q2)}
def encode(v):
    if isinstance(v,F):return str(v)
    raise TypeError(type(v).__name__)
def main():
    if '--verify' in sys.argv:
        cases=json.loads((ROOT/'certificates.json').read_text())
        for case in cases:
            p=problem(F(case['T']),F(case['gamma']) if case['gamma'] is not None else None)
            verify(p,{k:list(map(F,v)) for k,v in case['certificate'].items()})
        print('PASS',len(cases),'exact rational certificates');return
    hashes={}
    for name in ('iteration_01','iteration_02'):
        for p in (ROOT.parent/name).rglob('*'):
            if p.is_file():hashes[str(p.relative_to(ROOT.parent))]=hashlib.sha256(p.read_bytes()).hexdigest()
    hp=ROOT/'prior_hashes.json'
    if hp.exists():assert json.loads(hp.read_text())==hashes
    else:hp.write_text(json.dumps(hashes,indent=2))
    cases=[];rows=[]
    for T in (F(0),F(1,25),F(3,50),F(3,40),F(2,25),F(1,5)):
        p=problem(T);cert,val=solve(p)
        cases.append({'T':T,'gamma':None,'certificate':cert,'value':val})
        cap=(F(6,5)-8*T)/(F(8,5)-8*T) if T<=F(3,40) else F(0)
        assert -val==cap
        row={'T':T,'robust_max_coverage':cap}
        if cap:
            slope=(F(13,5)-8*T)/(F(6,5)-8*T)
            for g in (cap/2,cap):
                cert,val=solve(problem(T,g));assert val==slope*g
                cases.append({'T':T,'gamma':g,'certificate':cert,'value':val})
                for t in (F(0),T/2,T):
                    met=attaining(T,g,t);assert met['coverage']>=g and met['error_mass']<=met['coverage']/10
            row.update(slope=slope,at_capacity_low=attaining(T,cap,F(0)),at_capacity_high=attaining(T,cap,T))
        rows.append(row)
    # Direct joint-error enumeration of the attaining policies, independent of
    # the reduced LP, integrating randomized branches exactly.
    for T in (F(0),F(1,25),F(3,40)):
        K=F(3,5)-8*T;M=1+K;L=F(3,5)+K;g=L/M
        for t in (F(0),T):
            cov=err=n=F(0)
            for f1,f2,pr in [(0,0,F(3,5)+t),(0,1,F(1,5)-t),(1,0,F(1,5)-t),(1,1,t)]:
                cov+=pr*(K/M+(1/M)*int(f1==f2))
                err+=pr*(K/M*f1+(1/M)*int(f1==f2)*f1)
                n+=pr*(1+1/M)
            met=attaining(T,g,t)
            assert (cov,err,n)==(met['coverage'],met['error_mass'],met['references'])
    (ROOT/'certificates.json').write_text(json.dumps(cases,indent=2,default=encode))
    (ROOT/'results.json').write_text(json.dumps({'frontiers':rows,'certificate_count':len(cases),
       'threshold':F(3,40),'objective':'worst current-mode expected sensing cost, uniform over t in [0,T]',
       'prior_files':len(hashes)},indent=2,default=encode))
    print(json.dumps(rows,indent=2,default=encode));print('PASS all formulas, direct enumeration and certificates')
if __name__=='__main__':main()
