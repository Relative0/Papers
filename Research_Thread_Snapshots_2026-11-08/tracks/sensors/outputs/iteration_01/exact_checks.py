"""Exact finite sensor/actuator experiment; Python standard library only.

Run: python outputs/iteration_01/exact_checks.py
Writes results.json and policy_tree.txt next to this file. No network or RNG.
All optimization, rank, calibration and risk calculations use Fraction.
Only displayed logarithmic scores use floating point.
"""
from fractions import Fraction as F
from functools import lru_cache, reduce
from itertools import product
from math import log2
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parent
STATES=tuple(product((0,1),('H','R','U')))
EPS=F(1,10); DELTA=F(1,5); RHO=F(1,4)
PRIOR=tuple(F(1,2)*m for t in (0,1) for m in (F(2,5),F(2,5),F(1,5)))
COST={'P':F(1,100),'C':F(1,50),'R':F(2,25)}
TERMINALS=('a0','a1','abstain')

def kernel(e,h,eps=EPS,delta=DELTA):
    theta,mode=h
    if e=='R': return 1-delta if theta else delta
    truth=theta if e=='P' else 0
    if mode=='U': return F(1,2)
    return 1-eps if truth^(mode=='R') else eps

K={e:tuple(kernel(e,h) for h in STATES) for e in COST}

def update(b,e,y):
    w=tuple(v*(q if y else 1-q) for v,q in zip(b,K[e])); z=sum(w)
    assert z>0
    return z,tuple(v/z for v in w)

def terminal_losses(b,rho=RHO):
    p=sum(b[3:])
    return {'a0':p,'a1':1-p,'abstain':rho}

def optimizer(cost=COST,rho=RHO):
    @lru_cache(None)
    def solve(b,n):
        alternatives=terminal_losses(b,rho)
        if n:
            for e,c in cost.items():
                alternatives[e]=c+sum(z*solve(bb,n-1)[0]
                    for z,bb in (update(b,e,y) for y in (0,1)))
        action=min(alternatives,key=alternatives.get)
        return alternatives[action],action,alternatives
    return solve

def policy_leaves(solve,b=PRIOR,n=3,mass=F(1),path=(),cost_so_far=F(0)):
    value,action,alternatives=solve(b,n)
    if action in TERMINALS:
        return [{'history':path,'probability':mass,'posterior':b,
                 'action':action,'sensing_cost':cost_so_far}]
    leaves=[]
    for y in (0,1):
        z,bb=update(b,action,y)
        leaves+=policy_leaves(solve,bb,n-1,mass*z,path+((action,y),),cost_so_far+COST[action])
    return leaves

def entropy(p):
    return -sum(float(q)*log2(float(q)) for q in (p,1-p) if q)

def metrics(leaves):
    coverage=error=abstention=cost=brier=resolution=F(0)
    logscore=0.0
    groups={}
    by_mode={m:{'mass':F(0),'acted':F(0),'error':F(0)} for m in ('H','R','U')}
    for row in leaves:
        b=row['posterior']; w=row['probability']; a=row['action']; p=sum(b[3:])
        cost+=w*row['sensing_cost']; brier+=w*p*(1-p); resolution+=w*(p-F(1,2))**2
        logscore+=float(w)*entropy(p)
        group=groups.setdefault(p,{'mass':F(0),'event_mass':F(0)})
        group['mass']+=w; group['event_mass']+=w*p
        for i,(theta,mode) in enumerate(STATES):
            by_mode[mode]['mass']+=w*b[i]
            if a!='abstain':
                by_mode[mode]['acted']+=w*b[i]
                by_mode[mode]['error']+=w*b[i]*int(theta!=int(a[-1]))
        if a=='abstain': abstention+=w
        else:
            coverage+=w; error+=w*terminal_losses(b)[a]
    reliability=sum(g['mass']*(p-g['event_mass']/g['mass'])**2 for p,g in groups.items())
    assert coverage+abstention==1
    assert brier==reliability-resolution+F(1,4)
    for row in by_mode.values():
        row['coverage']=row['acted']/row['mass']
        row['selective_risk']=row['error']/row['acted'] if row['acted'] else None
    return {'coverage':coverage,'abstention':abstention,'unconditional_executed_error':error,
            'selective_risk':error/coverage,'sensing_cost':cost,
            'terminal_loss':error+RHO*abstention,'total_loss':cost+error+RHO*abstention,
            'theta_event_brier':brier,'theta_event_reliability':reliability,
            'theta_event_resolution':resolution,'theta_event_uncertainty':F(1,4),
            'theta_event_log_loss_bits':logscore,'forecast_groups':[
                {'q':p,**g,'event_rate':g['event_mass']/g['mass']} for p,g in sorted(groups.items())],
            'mode_conditional':by_mode}

def independent_alpha_check():
    # Enumerate every contingent tree through depth two as a SIX-STATE cost vector.
    # At the root, min_i,j (A_i+B_j)=min_i A_i+min_j B_j exhausts all
    # 21,918,630 depth-three trees without constructing their Cartesian square.
    vectors=[tuple(F(theta!=a) for theta,m in STATES) for a in (0,1)]
    vectors.append((RHO,)*6)
    counts=[3]
    for depth in (1,2):
        children=vectors
        vectors=[tuple(F(theta!=a) for theta,m in STATES) for a in (0,1)]+[(RHO,)*6]
        for e,c in COST.items():
            for left in children:
                for right in children:
                    vectors.append(tuple(c+(1-q)*v0+q*v1 for q,v0,v1 in zip(K[e],left,right)))
        counts.append(len(vectors))
    alternatives=terminal_losses(PRIOR)
    for e,c in COST.items():
        alternatives[e]=c+sum(min(sum(pi*(q if y else 1-q)*v
            for pi,q,v in zip(PRIOR,K[e],alpha)) for alpha in vectors) for y in (0,1))
    assert counts==[3,30,2703]
    return {'explicit_tree_counts_through_depth_2':counts,
            'depth_3_trees_exhausted_by_separability':3+3*len(vectors)**2,
            'root_alternatives':alternatives,'value':min(alternatives.values())}

def rank_and_det(matrix):
    a=[list(row) for row in matrix]; nr=len(a); nc=len(a[0]); rank=0; det=F(1)
    for col in range(nc):
        pivot=next((r for r in range(rank,nr) if a[r][col]),None)
        if pivot is None: continue
        if pivot!=rank: a[pivot],a[rank]=a[rank],a[pivot]; det=-det
        v=a[rank][col]; det*=v
        a[rank]=[x/v for x in a[rank]]
        for r in range(rank+1,nr):
            v=a[r][col]
            a[r]=[x-v*y for x,y in zip(a[r],a[rank])]
        rank+=1
        if rank==nr: break
    return rank,(det if nr==nc and rank==nr else F(0))

def block_matrix(design,eps=EPS,delta=DELTA):
    return [[reduce(lambda x,y:x*y,
        (kernel(e,h,eps,delta) if y else 1-kernel(e,h,eps,delta)
         for e,y in zip(design,ys)),F(1)) for h in STATES]
        for ys in product((0,1),repeat=len(design))]

def identifiability_checks():
    rp=block_matrix('RP'); rpp=block_matrix('RPP')
    # Collapse ordered PP outcomes to their count k, keeping reference answer.
    compressed=[]
    ordered=list(product((0,1),repeat=3))
    for r,k in product((0,1),range(3)):
        compressed.append([sum(rpp[i][j] for i,ys in enumerate(ordered)
                               if ys[0]==r and sum(ys[1:])==k) for j in range(6)])
    det=rank_and_det(compressed)[1]
    expected=(1-2*DELTA)**3*(1-2*EPS)**6/4
    assert abs(det)==expected
    matrices={'R':block_matrix('R'),'RP':rp,'RPP':rpp,
        'pooled_single_P_C_R':sum((block_matrix(d) for d in ('P','C','R')),[]),
        'pooled_PP_PC_R':sum((block_matrix(d) for d in ('PP','PC','R')),[])}
    ranks={name:rank_and_det(m)[0] for name,m in matrices.items()}
    assert ranks=={'R':2,'RP':4,'RPP':6,'pooled_single_P_C_R':4,'pooled_PP_PC_R':6}
    for theta in (0,1):
        i=3*theta
        assert all(row[i+2]==(row[i]+row[i+1])/2 for row in rp)
    # The algebraic inversion of pooled moments is checked on every basis law.
    for chosen in range(6):
        w=[F(i==chosen) for i in range(6)]
        z=[1-2*t for t,m in STATES]; s=[{'H':1,'R':-1,'U':0}[m] for t,m in STATES]
        ez=sum(a*b for a,b in zip(w,z)); es=sum(a*b for a,b in zip(w,s))
        ezs=sum(a*b*c for a,b,c in zip(w,z,s)); es2=sum(a*b*b for a,b in zip(w,s))
        ezs2=sum(a*b*c*c for a,b,c in zip(w,z,s))
        recovered=[]
        for zz in (1,-1):
            m0=(1+zz*ez)/2; m1=(es+zz*ezs)/2; m2=(es2+zz*ezs2)/2
            recovered.extend(((m2+m1)/2,(m2-m1)/2,m0-m2))
        assert recovered==w
    # State separation is weaker than mixture-weight identifiability.
    assert len(set(zip(*rp)))==6
    assert len(set(zip(*block_matrix('P'))))==3
    assert len(set(zip(*block_matrix('PC'))))==5
    boundary=[]
    for eps,delta in product((F(0),F(1,10),F(1,2)),(F(0),F(1,5),F(1,2))):
        boundary.append({'eps':eps,'delta':delta,'RPP_rank':rank_and_det(block_matrix('RPP',eps,delta))[0]})
    return {'ranks':ranks,'RPP_compressed_determinant':det,'absolute_formula':expected,
            'mixture_inversion_basis_checks':6,'RP_distinct_state_columns':6,'boundaries':boundary}

def fixed_design_loss(design):
    terminal=F(0)
    for ys in product((0,1),repeat=len(design)):
        b=PRIOR; mass=F(1)
        for e,y in zip(design,ys):
            z,b=update(b,e,y); mass*=z
        terminal+=mass*min(terminal_losses(b).values())
    return terminal+sum(COST[e] for e in design)

def counterexample_checks():
    # Two calibrated experiments on the SAME balanced binary target.
    aq=F(6,25); a_brier=aq*(1-aq); a_risk=min(aq,RHO)
    b_brier=F(4,5)*F(1,4); b_risk=F(4,5)*RHO
    assert a_brier<b_brier and a_risk>b_risk
    # Persistent hidden U-orientation is an equal H/R mixture, even across P/C.
    # Hence its columns satisfy the mixture equality on every fixed block.
    sticky_count=0
    for n in range(5):
        for design in product(COST,repeat=n):
            m=block_matrix(design)
            for theta in (0,1):
                i=3*theta
                sticky_u=[(row[i]+row[i+1])/2 for row in m]
                assert sum(sticky_u)==1
            sticky_count+=1
    return {'calibrated_A':{'brier':a_brier,'costed_terminal_risk':a_risk,
                            'log_loss_bits':entropy(aq)},
            'calibrated_B':{'brier':b_brier,'costed_terminal_risk':b_risk,
                            'log_loss_bits':0.8},
            'sticky_U_fixed_design_laws_constructed_through_length_4':sticky_count,
            'note':'Sticky-U equality is by construction of its mixture kernel; adaptive extension follows by induction, not from this finite check.'}

def main():
    solve=optimizer(); horizons={n:solve(PRIOR,n)[0] for n in range(5)}
    assert [horizons[i] for i in range(4)]==[RHO,RHO,RHO,F(5453,25000)]
    leaves=policy_leaves(solve); met=metrics(leaves)
    assert met['coverage']==F(189,250) and met['selective_risk']==F(61,378)
    assert met['sensing_cost']==F(439,12500) and met['total_loss']==horizons[3]
    independent=independent_alpha_check()
    assert independent['root_alternatives']==solve(PRIOR,3)[2]
    fixed=[]
    for n in range(4):
        options=[(fixed_design_loss(d),''.join(d)) for d in product(COST,repeat=n)]
        best=min(options)
        fixed.append({'exact_length':n,'best_design':best[1],'loss':best[0]})
    libraries={name:optimizer({e:COST[e] for e in es})(PRIOR,3)[0]
               for name,es in {'all':'PCR','no_reference':'PC','no_calibration':'PR','no_primary':'CR'}.items()}
    sensitivity=[]
    for cr in (F(0),F(1,50),F(1,25),F(1,20),F(3,50),F(2,25),F(1,10)):
        sc=optimizer({**COST,'R':cr}); v,a,alt=sc(PRIOR,3)
        sensitivity.append({'reference_cost':cr,'optimal_value':v,'first_action':a})
    result={'contract':{'states':STATES,'prior':PRIOR,'eps':EPS,'delta':DELTA,
                        'costs':COST,'abstention_loss':RHO,'horizon':3},
            'optimal_values_by_horizon':horizons,'root_alternatives_h3':solve(PRIOR,3)[2],
            'metrics':met,'leaves':leaves,'independent_policy_check':independent,
            'best_fixed_designs':fixed,'restricted_libraries_h3':libraries,
            'reference_cost_sensitivity':sensitivity,
            'identifiability':identifiability_checks(),'counterexamples':counterexample_checks(),
            'dp_cached_states':solve.cache_info()._asdict()}
    def serial(x):
        if isinstance(x,F): return {'exact':str(x),'decimal':float(x)}
        raise TypeError(type(x).__name__)
    (ROOT/'results.json').write_text(json.dumps(result,indent=2,default=serial),encoding='utf-8')
    lines=[]
    def show(b,n,prefix=''):
        v,a,alt=solve(b,n); lines.append(f'{prefix}choose {a}; value={v}; P(theta=1)={sum(b[3:])}; posterior={b}')
        if a not in TERMINALS:
            for y in (0,1):
                z,bb=update(b,a,y); lines.append(f'{prefix}  {a}={y}, probability={z}')
                show(bb,n-1,prefix+'    ')
    show(PRIOR,3)
    (ROOT/'policy_tree.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('optimal_values_by_horizon','root_alternatives_h3',
        'metrics','best_fixed_designs','restricted_libraries_h3','reference_cost_sensitivity',
        'identifiability','counterexamples','dp_cached_states')},indent=2,default=serial))
    print('ALL EXACT ASSERTIONS PASSED')

if __name__=='__main__': main()
