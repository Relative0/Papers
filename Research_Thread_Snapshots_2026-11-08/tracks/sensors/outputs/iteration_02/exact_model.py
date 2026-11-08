"""Bounded reliability-change model. Fraction calculations and exact LP certificates.
python exact_model.py          # scipy proposes LP solutions; exact checks certify
python exact_model.py --verify # verify saved certificates without scipy
"""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from pathlib import Path
import json,sys,hashlib
ROOT=Path(__file__).resolve().parent
MODES=('H','R','U'); PI=(F(2,5),F(2,5),F(1,5))
EPS=F(1,10); DELTA=F(1,5); RHO=F(1,4); CR=F(2,25); BASE=F(3,100)

def p1(theta,m):
    if m=='U':return F(1,2)
    return 1-EPS if theta^(m=='R') else EPS

def mass(h,c,p,refs=(),sticky=False):
    """Joint law indexed (theta,current mode); includes initial CP answers."""
    out=[]
    for theta,m in product((0,1),MODES):
        j=MODES.index(m); value=F(0)
        for i,old in enumerate(MODES):
            tr=(1-h)*int(i==j)+h*PI[j]
            kc=p1(0,old); kp=p1(theta,m)
            value+=F(1,2)*PI[i]*tr*(kc if c else 1-kc)*(kp if p else 1-kp)
        if sticky and refs:
            value*= (1-DELTA if refs[0]==theta else DELTA) if len(set(refs))==1 else 0
        else:
            for r in refs:value*=1-DELTA if r==theta else DELTA
        out.append(value)
    return tuple(out)

def normalize(v):return tuple(x/sum(v) for x in v)
def losses(b):
    p=sum(b[3:]);return {'a0':p,'a1':1-p,'X':RHO}

def bayes_policy(h):
    @lru_cache(None)
    def solve(c,p,refs):
        w=mass(h,c,p,refs);b=normalize(w);options=losses(b)
        if len(refs)<2:
            options['Q']=CR+sum(sum(mass(h,c,p,refs+(r,)))/sum(w)*solve(c,p,refs+(r,))[0] for r in (0,1))
        action=min(options,key=options.get)
        return options[action],action
    return {(c,p,refs):solve(c,p,refs)[1] for c,p in product((0,1),repeat=2)
            for n in range(3) for refs in product((0,1),repeat=n)}

def policy_metrics(policy,true_h,assumed_h=None,sticky=False):
    coverage=[F(0)]*3; error=[F(0)]*3; queries=[F(0)]*3
    brier=F(0); groups={}; leaves=[]
    def walk(c,p,refs):
        nonlocal brier
        w=mass(true_h,c,p,refs,sticky);a=policy[(c,p,refs)]
        if sum(w)==0:return
        if a=='Q':
            for j in range(3):queries[j]+=(w[j]+w[j+3])/PI[j]
            for r in (0,1):walk(c,p,refs+(r,))
            return
        for j in range(3):
            if a!='X':
                coverage[j]+=(w[j]+w[j+3])/PI[j]
                error[j]+=w[j if a=='a1' else j+3]/PI[j]
        forecast_mass=mass(assumed_h if assumed_h is not None else true_h,c,p,refs)
        q=sum(forecast_mass[3:])/sum(forecast_mass)
        brier+=sum(w[:3])*q*q+sum(w[3:])*(1-q)**2
        g=groups.setdefault(q,[F(0),F(0)]);g[0]+=sum(w);g[1]+=sum(w[3:])
        leaves.append({'c':c,'p':p,'refs':refs,'action':a,'mass':sum(w),'forecast':q})
    for c,p in product((0,1),repeat=2):walk(c,p,())
    cov=sum(pi*x for pi,x in zip(PI,coverage));err=sum(pi*x for pi,x in zip(PI,error));n=sum(pi*x for pi,x in zip(PI,queries))
    rel=sum(w*(q-y/w)**2 for q,(w,y) in groups.items())
    return {'coverage_by_mode':coverage,'error_mass_by_mode':error,
            'risk_by_mode':[e/c if c else None for e,c in zip(error,coverage)],
            'references_by_mode':queries,'coverage':cov,'error_mass':err,
            'expected_references':n,'total_loss':BASE+CR*n+err+RHO*(1-cov),
            'brier':brier,'reliability':rel,'leaves':leaves}

def lp_problem(h,gamma,alpha=F(1,10),worst=False):
    histories=[(c,p,rs) for c,p in product((0,1),repeat=2) for n in range(3) for rs in product((0,1),repeat=n)]
    variables=[(hist,a) for hist in histories for a in (('a0','a1','X','Q') if len(hist[2])<2 else ('a0','a1','X'))]
    index={v:i for i,v in enumerate(variables)};N=len(variables)+int(worst)
    Aeq=[];beq=[]
    for hist in histories:
        row=[F(0)]*N
        for a in ('a0','a1','X','Q'):
            if (hist,a) in index:row[index[(hist,a)]]=1
        if hist[2]:row[index[((hist[0],hist[1],hist[2][:-1]),'Q')]]=-1
        Aeq.append(row);beq.append(F(not hist[2]))
    coverage=[[F(0)]*N for _ in MODES];err=[[F(0)]*N for _ in MODES];nr=[[F(0)]*N for _ in MODES]
    for k,(hist,a) in enumerate(variables):
        w=mass(h,*hist)
        for j in range(3):
            lm=(w[j]+w[j+3])/PI[j]
            if a=='Q':nr[j][k]=lm
            elif a!='X':
                coverage[j][k]=lm;err[j][k]=w[j if a=='a1' else j+3]/PI[j]
    Aub=[];bub=[]
    for j in range(3):
        Aub.append([-v for v in coverage[j]]);bub.append(-gamma)
        Aub.append([e-alpha*c for e,c in zip(err[j],coverage[j])]);bub.append(F(0))
    if worst:
        for j in range(3):
            row=nr[j][:];row[-1]=-1;Aub.append(row);bub.append(F(0))
        obj=[F(0)]*(N-1)+[F(1)]
    else:obj=[sum(PI[j]*nr[j][i] for j in range(3)) for i in range(N)]
    return {'h':h,'gamma':gamma,'alpha':alpha,'worst':worst,'variables':variables,
            'c':obj,'Aeq':Aeq,'beq':beq,'Aub':Aub,'bub':bub,
            'coverage':coverage,'error':err,'nr':nr}

def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))
def check_certificate(prob,cert):
    x=cert['x'];yu=cert['yu'];ye=cert['ye'];N=len(x)
    assert N==len(prob['c'])==96+int(prob['worst'])
    assert len(yu)==len(prob['bub'])==6+3*int(prob['worst'])
    assert len(ye)==len(prob['beq'])==28
    assert all(len(row)==N for row in prob['Aub']+prob['Aeq'])
    assert all(v>=0 for v in x)
    assert all(dot(a,x)==b for a,b in zip(prob['Aeq'],prob['beq']))
    assert all(dot(a,x)<=b for a,b in zip(prob['Aub'],prob['bub']))
    assert all(y<=0 for y in yu)
    slacks=[prob['c'][i]-sum(a[i]*y for a,y in zip(prob['Aub'],yu))-sum(a[i]*y for a,y in zip(prob['Aeq'],ye)) for i in range(N)]
    assert all(s>=0 for s in slacks)
    primal=dot(prob['c'],x);dual=dot(prob['bub'],yu)+dot(prob['beq'],ye)
    assert primal==dual
    return {'objective_references':primal,'coverage':[dot(row,x) for row in prob['coverage']],
            'error':[dot(row,x) for row in prob['error']],
            'references':[dot(row,x) for row in prob['nr']],
            'variables':N,'flow_equalities':len(prob['beq']),'primal_dual_gap':primal-dual,
            'nonzero_realization_entries':sum(v!=0 for v in x)}

def solve_lp(prob):
    import scipy.optimize
    res=scipy.optimize.linprog([float(v) for v in prob['c']],
        A_ub=[[float(v) for v in a] for a in prob['Aub']],b_ub=list(map(float,prob['bub'])),
        A_eq=[[float(v) for v in a] for a in prob['Aeq']],b_eq=list(map(float,prob['beq'])),method='highs')
    if not res.success: return {'solver_status':int(res.status),'message':res.message}
    for limit in (10000,1000000,1000000000,1000000000000):
        cert={k:[F(float(v)).limit_denominator(limit) for v in vals]
              for k,vals in [('x',res.x),('yu',res.ineqlin.marginals),('ye',res.eqlin.marginals)]}
        try:
            checked=check_certificate(prob,cert)
            return {'certificate':cert,'checked':checked}
        except AssertionError:pass
    raise AssertionError('Numerical solution lacks an exact certificate')

def serial(x):
    if isinstance(x,F):return str(x)
    raise TypeError(type(x).__name__)

def explicit_mean_policy(prob,reference_only=False):
    """Scaled maximum-coverage policy; realization weights, not probabilities."""
    scale=4*prob['gamma']/3;out=[]
    for (c,p,rs),a in prob['variables']:
        if not rs:val=scale if a=='Q' else (1-scale if a=='X' else F(0))
        elif len(rs)==1:
            stop=F(7,32) if reference_only else (F(7,16) if rs[0]==c^p else F(0))
            val=scale*((1-stop) if a=='Q' else (stop if a=='a'+str(rs[0]) else F(0)))
        else:
            reach=scale*((F(25,32)) if reference_only else (F(9,16) if rs[0]==c^p else F(1)))
            chosen='a'+str(rs[0]) if rs[0]==rs[1] else 'X'
            val=reach if a==chosen else F(0)
        out.append(val)
    return out

def evaluate_realization(prob,x,true_h,sticky=False):
    coverage=[F(0)]*3;errors=[F(0)]*3;refs=[F(0)]*3
    for ((c,p,rs),a),v in zip(prob['variables'],x):
        w=mass(true_h,c,p,rs,sticky)
        for j in range(3):
            z=(w[j]+w[j+3])/PI[j]
            if a=='Q':refs[j]+=z*v
            elif a!='X':
                coverage[j]+=z*v;errors[j]+=w[j if a=='a1' else j+3]/PI[j]*v
    return {'coverage':coverage,'errors':errors,'risk':[e/c if c else None for e,c in zip(errors,coverage)],
            'references':refs,'mean_references':dot(PI,refs)}

def main():
    if '--verify' in sys.argv:
        saved=json.loads((ROOT/'certificates.json').read_text())
        for case in saved:
            prob=lp_problem(F(case['h']),F(case['gamma']),worst=case['worst'])
            cert={k:list(map(F,v)) for k,v in case['certificate'].items()}
            check_certificate(prob,cert)
        print(f'PASS: {len(saved)} exact primal/dual certificates, no solver used.');return
    parent=ROOT.parent/'iteration_01'
    hashes={str(p.relative_to(parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in parent.rglob('*') if p.is_file()}
    hashpath=ROOT/'iteration01_hashes.json'
    if not hashpath.exists():hashpath.write_text(json.dumps(hashes,indent=2))
    else:assert json.loads(hashpath.read_text())==hashes
    for h in (F(0),F(1,4),F(1,2),F(1)):
        total=tuple(sum(mass(h,c,p)[i] for c,p in product((0,1),repeat=2)) for i in range(6))
        assert total==tuple(pi/2 for t in (0,1) for pi in PI)
        for c,p in product((0,1),repeat=2):assert sum(mass(h,c,p))==F(1,4)
        moment=sum((-1)**(c+p+r)*sum(mass(h,c,p,(r,))) for c,p,r in product((0,1),repeat=3))
        assert moment==F(192,625)*(1-h)
        error=[sum(mass(h,c,p)[j if c^p else j+3] for c,p in product((0,1),repeat=2))/PI[j] for j in range(3)]
        assert error==[F(9,50)+F(8,25)*h,F(9,50)+F(8,25)*h,F(1,2)]
    true_h=F(1,4);stale=bayes_policy(F(0));updated=bayes_policy(true_h)
    compiled=dict(updated)
    assert all(compiled[k]==updated[k] for k in updated)
    compiled_table=[{'c':c,'p':p,'refs':rs,'action':compiled[(c,p,rs)],
                     'q_theta1':sum(mass(true_h,c,p,rs)[3:])/sum(mass(true_h,c,p,rs))}
                    for c,p,rs in compiled]
    (ROOT/'compiled_policy.json').write_text(json.dumps(compiled_table,indent=2,default=serial))
    comparisons={name:policy_metrics(pol,true_h,assumed) for name,pol,assumed in
                 [('stale',stale,F(0)),('updated',updated,true_h),('compiled',compiled,true_h)]}
    assert comparisons['updated']==comparisons['compiled']
    rate_comparisons={str(h):{'stale':policy_metrics(stale,h,F(0)),
                             'updated':policy_metrics(bayes_policy(h),h,h)} for h in (F(2,5),F(1,2))}
    # Exact Bellman values at every endpoint of the derived affine pieces and
    # interior points; proof of the pieces is in report.txt.
    threshold=F(1453,3328);branch_change=F(1419,4544)
    for h in (F(0),F(1,4),branch_change,F(2,5),threshold,F(1,2),F(1)):
        e=F(61,250)+F(32,125)*h
        formula=min(RHO,F(13,100)+F(7,20)*e,F(22,125)+F(26,125)*e)
        assert policy_metrics(bayes_policy(h),h,h)['total_loss']==BASE+formula
    cases=[];summary=[]
    for h,gamma,worst in [(F(1,4),g,w) for g in (F(1,4),F(1,2),F(3,4)) for w in (False,True)]+[(h,F(3,4),False) for h in (F(0),F(1,2),F(1))]:
        prob=lp_problem(h,gamma,worst=worst);sol=solve_lp(prob)
        assert 'certificate' in sol
        case={'h':h,'gamma':gamma,'worst':worst,**sol};cases.append(case)
        summary.append({k:v for k,v in case.items() if k!='certificate'})
    (ROOT/'certificates.json').write_text(json.dumps(cases,indent=2,default=serial))
    dualcase=next(row for row in cases if row['h']==F(1,4) and row['gamma']==F(1,2) and not row['worst'])
    prob=lp_problem(F(1,4),F(1,2));cert=dualcase['certificate']
    intercept=dot(prob['beq'],cert['ye'])
    slope=-sum(cert['yu'][i] for i in (0,2,4))
    assert intercept==0 and slope==F(11539,5000)
    for gamma in (F(0),F(1,4),F(1,2),F(3,4)):
        prob=lp_problem(F(1,4),gamma)
        check_certificate(prob,{**cert,'x':explicit_mean_policy(prob)})
    prob=lp_problem(F(1,4),F(3,4));counterexamples={}
    for name,reference_only in [('mean_optimal',False),('worst_optimal',True)]:
        x=explicit_mean_policy(prob,reference_only)
        good=evaluate_realization(prob,x,F(1,4))
        bad=evaluate_realization(prob,x,F(1,4),True)
        assert bad['coverage']==[F(1)]*3 and bad['risk']==[DELTA]*3
        assert good['coverage']==[F(3,4)]*3 and all(v<=F(1,10) for v in good['risk'])
        assert good['references']==bad['references']
        counterexamples[name]={'independent':good,'shared_reference_error':bad}
    results={'contract':{'epsilon':EPS,'delta':DELTA,'hazard':true_h,'alpha':F(1,10),'reference_cost':CR,'mandatory_pair_cost':BASE},
             'comparisons':comparisons,'rate_comparisons':rate_comparisons,'lp_results':summary,
             'thresholds':{'refresh_branch_change':branch_change,'refresh_stopping':threshold,
                           'actual_mode_change_at_stopping':F(16,25)*threshold},
             'mean_cost_frontier_h_quarter':{'dual_intercept':intercept,'slope':slope,'coverage_interval':['0','3/4']},
             'reference_correlation_counterexample':counterexamples,
             'reference_frontier':{'max_coverage':F(3,4),'slope_expected_references':F(19,8)},
             'sticky_reference_at_max_coverage':{'coverage':F(1),'risk':DELTA,'expected_references':F(57,32)},
             'iteration01_hashes_match':True}
    (ROOT/'results.json').write_text(json.dumps(results,indent=2,default=serial))
    for name,row in comparisons.items():print(name,{k:row[k] for k in ['total_loss','coverage','risk_by_mode','expected_references','brier','reliability']})
    for row in summary:print(row)
    print('PASS: exact model, comparisons, and LP certificates.')

if __name__=='__main__':main()
