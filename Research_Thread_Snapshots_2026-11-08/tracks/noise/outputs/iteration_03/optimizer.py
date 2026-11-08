"""Finite known-noise RF policy LP, with exact rational primal/dual certificates.
SciPy proposes column weights. Fraction arithmetic certifies the final answer.
Iteration 03 copy, extended with gate_max and ppr_hc. Original kept unchanged.
"""
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import json
from scipy.optimize import linprog

Q={'q':(0,1,1,0),'r':(1,1,0,0)}
LABEL=(0,1,2,0)
ACTIONS=(('q',15),('r',3),('r',6),('r',12))
PRICE=F(1,50)

def K(e,y,h): return F(4 if Q[e][h]==y else 1,5)
def rf(bits,c):
    hs=[h for h in range(4) if c>>h&1]
    if c&1 and c&8:return bits[0]<=bits[3]
    if c&1:return bits[0]==0 or all(bits[h] for h in hs)
    if c&8:return bits[3]==1 or all(bits[h]==0 for h in hs)
    return True
ALL_ACTIONS=tuple((e,c) for e in Q for c in range(1,16) if rf(Q[e],c))

@lru_cache(None)
def metrics(p):
    if p[0]=='stop':
        return tuple((F(0),F(LABEL[h]!=p[1]),F(0)) for h in range(4))
    _,e,c,p0,p1=p
    a,b=metrics(p0),metrics(p1)
    return tuple((F(1) if not(c>>h&1) else K(e,0,h)*a[h][0]+K(e,1,h)*b[h][0],
                  K(e,0,h)*a[h][1]+K(e,1,h)*b[h][1],
                  1+K(e,0,h)*a[h][2]+K(e,1,h)*b[h][2]) for h in range(4))

def pricing(horizon,w,lam,price=PRICE,mode='free',alpha=F(1,50),all_carriers=False,sample_w=None):
    """Exact min weighted loss + first-failure penalties over ALL policies.
    mode 'ppr' admits carriers containing the original-prior PPR core.
    mode 'gate' bounds survival-conditioned immediate exclusion after selection.
    """
    actions=ACTIONS if mode=='gate_max' else ALL_ACTIONS
    @lru_cache(None)
    def dp(l,d,n):
        stops=[(sum(w[h]*l[h]*(LABEL[h]!=label) for h in range(4)),('stop',label)) for label in range(3)]
        best=min(stops,key=lambda x:x[0])
        if n==0:return best
        for e,c in actions:
            if mode in ('ppr','ppr_hc'):
                core=sum(1<<h for h in range(4) if 4*l[h]>alpha*sum(l))
                if core&c!=core:continue
            if mode in ('gate','gate_max','ppr_hc'):
                live=sum(l[h] for h in range(4) if d>>h&1)
                excluded=sum(l[h] for h in range(4) if d>>h&1 and not(c>>h&1))
                if live and excluded>alpha*live:continue
            immediate=sum(lam[h]*l[h] for h in range(4) if d>>h&1 and not(c>>h&1))
            sw=sample_w if sample_w is not None else tuple(price*x for x in w)
            v=immediate+sum(sw[h]*l[h] for h in range(4))
            children=[]
            for y in (0,1):
                val,p=dp(tuple(l[h]*K(e,y,h) for h in range(4)),d&c,n-1)
                v+=val;children.append(p)
            if v<best[0]:best=(v,('test',e,c,*children))
        return best
    result=dp((F(1),)*4,15,horizon)
    return result,dp.cache_info()._asdict()

def frac(x):return F(float(x)).limit_denominator(1000000)

def exact_linear(rows,rhs,approx):
    import sympy as s
    zz=s.symbols('z:'+str(len(approx)))
    solution=next(iter(s.linsolve((s.Matrix(rows),s.Matrix(rhs)),zz)))
    replacements={z:s.Rational(frac(a).numerator,frac(a).denominator) for z,a in zip(zz,approx)}
    return tuple(F(x.subs(replacements)) for x in solution)

def reconstruct_dual(result,rr,ll,objective):
    nr=len(rr);m=len(ll[0]); nw=4 if objective=='minimax' else 0
    approx=([-x for x in result.ineqlin.marginals[nr:]] if nw else [])+[-x for x in result.ineqlin.marginals[:nr]]+[result.eqlin.marginals[0]]
    rows=[];rhs=[]
    if nw:rows.append([1]*4+[0]*(nr+1));rhs.append(F(1))
    for i,x in enumerate(approx[:-1]):
        if abs(x)<1e-9:
            row=[0]*len(approx);row[i]=1;rows.append(row);rhs.append(F(0))
    for j,x in enumerate(result.x[:m]):
        if x>1e-8:
            rows.append(([ll[h][j] for h in range(4)] if nw else [])+[rr[h][j] for h in range(nr)]+[-1])
            rhs.append(F(0) if nw else -sum(ll[h][j] for h in range(4))/4)
    exact=exact_linear(rows,rhs,approx)
    return (exact[:4] if nw else (F(1,4),)*4),exact[nw:nw+nr]

def solve(horizon,delta,objective='minimax',risk='state',price=PRICE,mode='free',alpha=F(1,50)):
    policies=[('stop',i) for i in range(3)]
    for iteration in range(120):
        ms=[metrics(p) for p in policies]
        rr=[[m[h][0] for m in ms] for h in range(4)]
        if risk=='bayes':rr=[[sum(m[h][0] for h in range(4))/4 for m in ms]]
        ll=[[m[h][1]+price*m[h][2] for m in ms] for h in range(4)]
        if objective=='minimax':
            A=[list(map(float,row))+[0] for row in rr]+[list(map(float,row))+[-1] for row in ll]
            rhs=[float(delta)]*len(rr)+[0]*4
            result=linprog([0]*len(ms)+[1],A_ub=A,b_ub=rhs,A_eq=[[1]*len(ms)+[0]],b_eq=[1],bounds=(0,None),method='highs')
            lam0=[frac(-x) for x in result.ineqlin.marginals[:len(rr)]]
            w=tuple(frac(-x) for x in result.ineqlin.marginals[len(rr):])
        else:
            obj=[float(sum(ll[h][j] for h in range(4))/4) for j in range(len(ms))]
            result=linprog(obj,A_ub=[[float(x) for x in row] for row in rr],b_ub=[float(delta)]*len(rr),A_eq=[[1]*len(ms)],b_eq=[1],bounds=(0,None),method='highs')
            lam0=[frac(-x) for x in result.ineqlin.marginals]
            w=(F(1,4),)*4
        assert result.success,result.message
        w,lam0=reconstruct_dual(result,rr,ll,objective)
        lam=tuple(lam0 if risk=='state' else [lam0[0]/4]*4)
        assert sum(w)==1 and min((*lam,*w))>=0
        (v,p),stats=pricing(horizon,w,lam,price,mode,alpha)
        dual=v-delta*sum(lam)
        if float(dual)<result.fun-1e-9:
            assert p not in policies,'duplicate pricing column'
            policies.append(p);continue
        support=[j for j,x in enumerate(result.x[:len(ms)]) if x>1e-8]
        nv=len(support)+(objective=='minimax')
        erows=[[1]*len(support)+([0] if objective=='minimax' else [])];erhs=[F(1)]
        for i,lm in enumerate(lam0):
            if lm>0:erows.append([rr[i][j] for j in support]+([0] if objective=='minimax' else []));erhs.append(delta)
        if objective=='minimax':
            for h in range(4):
                if w[h]>0:erows.append([ll[h][j] for j in support]+[-1]);erhs.append(F(0))
        approx=[result.x[j] for j in support]+([result.fun] if objective=='minimax' else [])
        recovered=exact_linear(erows,erhs,approx)
        weights=[F(0)]*len(ms)
        for j,x in zip(support,recovered):weights[j]=x
        assert min(weights)>=0
        assert sum(weights)==1,weights
        agg=tuple(tuple(sum(weights[j]*ms[j][h][k] for j in range(len(ms))) for k in range(3)) for h in range(4))
        rvalues=[a[0] for a in agg] if risk=='state' else [sum(a[0] for a in agg)/4]
        assert max(rvalues)<=delta
        losses=[a[1]+price*a[2] for a in agg]
        primal=max(losses) if objective=='minimax' else sum(losses)/4
        assert primal==dual,(primal,dual,weights,w,lam)
        return {'horizon':horizon,'delta':delta,'price':price,'objective_type':objective,'risk_type':risk,'mode':mode,
                'objective':primal,'state_metrics':agg,'dual':{'w':w,'lambda':lam,'minimum_weighted_value':v,'bound':dual},
                'mixture':[{'weight':a,'policy':p,'metrics':metrics(p)} for a,p in zip(weights,policies) if a],
                'columns':len(policies),'pricing_states':stats['currsize']}
    raise RuntimeError('column iteration cap')

def encode(x):
    if isinstance(x,F):return str(x)
    if isinstance(x,dict):return {k:encode(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [encode(v) for v in x]
    return x

def risk_curve(horizon=3,price=PRICE):
    cache={}
    def get(d):
        if d not in cache:cache[d]=solve(horizon,d,price=price)
        return cache[d]
    segments=[]
    def split(a,b):
        assert len(cache)<80,'parametric solve cap'
        aa,bb=get(a),get(b)
        sa=-sum(aa['dual']['lambda']);sb=-sum(bb['dual']['lambda'])
        va,vb=aa['objective'],bb['objective']
        if vb==va+sa*(b-a) or va==vb+sb*(a-b):
            slope=(vb-va)/(b-a)
            witness=aa if sa==slope else bb
            segments.append({'left':a,'right':b,'intercept':va-slope*a,'slope':slope,'dual':witness['dual']});return
        x=(vb-sb*b-va+sa*a)/(sa-sb)
        assert a<x<b,(a,x,b)
        get(x);split(a,x);split(x,b)
    split(F(0),F(1))
    merged=[]
    for seg in segments:
        if merged and (seg['intercept'],seg['slope'])==(merged[-1]['intercept'],merged[-1]['slope']):merged[-1]['right']=seg['right']
        else:merged.append(dict(seg))
    return {'horizon':horizon,'price':price,'segments':merged,'knots':[cache[d] for d in sorted(cache)]}

def min_samples(horizon,delta,error_cap,mode='free'):
    if error_cap>=F(2,3):
        mix=[{'weight':F(1,3),'policy':('stop',i),'metrics':metrics(('stop',i))} for i in range(3)]
        return {'horizon':horizon,'delta':delta,'error_cap':error_cap,'max_expected_samples':F(0),
                'state_metrics':((F(0),F(2,3),F(0)),)*4,
                'dual':{'lambda':(F(0),)*4,'gamma':(F(0),)*4,'w':(F(1,4),)*4,'minimum_weighted_value':F(0),'bound':F(0)},'mixture':mix,'columns':3}
    start=solve(horizon,delta,price=F(0),mode=mode)
    if start['objective']>error_cap:
        return {'horizon':horizon,'delta':delta,'error_cap':error_cap,'mode':mode,'infeasible':True,'minimum_error_certificate':start}
    policies=[p['policy'] for p in start['mixture']]+[('stop',i) for i in range(3)]
    for iteration in range(100):
        ms=[metrics(p) for p in policies];m=len(ms)
        rows=[[v[h][k] for v in ms]+([-1] if k==2 else [0]) for k in range(3) for h in range(4)]
        rhs=[delta]*4+[error_cap]*4+[F(0)]*4
        sol=linprog([0]*m+[1],A_ub=[[float(x) for x in row] for row in rows],b_ub=list(map(float,rhs)),A_eq=[[1]*m+[0]],b_eq=[1],bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
        assert sol.success
        approx=[-x for x in sol.ineqlin.marginals]+[sol.eqlin.marginals[0]]
        eq=[[0]*8+[1]*4+[0]];er=[F(1)]
        for i,x in enumerate(approx[:-1]):
            if abs(x)<1e-9:
                row=[0]*13;row[i]=1;eq.append(row);er.append(F(0))
        for j,x in enumerate(sol.x[:m]):
            if x>1e-8:eq.append([rows[i][j] for i in range(12)]+[-1]);er.append(F(0))
        dd=exact_linear(eq,er,approx);lam=dd[:4];gamma=dd[4:8];w=dd[8:12]
        assert min(dd[:12])>=0 and sum(w)==1
        (v,p),stats=pricing(horizon,gamma,lam,sample_w=w,mode=mode)
        dual=v-delta*sum(lam)-error_cap*sum(gamma)
        if float(dual)<sol.fun-1e-8:
            assert p not in policies;policies.append(p);continue
        support=[j for j,x in enumerate(sol.x[:m]) if x>1e-8]
        eq=[[1]*len(support)+[0]];er=[F(1)]
        for i,x in enumerate(dd[:12]):
            if x>0:eq.append([rows[i][j] for j in support]+[rows[i][-1]]);er.append(rhs[i])
        ww=exact_linear(eq,er,[sol.x[j] for j in support]+[sol.fun])
        assert min(ww)>=0 and sum(ww[:-1])==1
        agg=tuple(tuple(sum(ww[ii]*ms[j][h][k] for ii,j in enumerate(support)) for k in range(3)) for h in range(4))
        assert max(x[0] for x in agg)<=delta and max(x[1] for x in agg)<=error_cap
        primal=max(x[2] for x in agg);assert primal==dual
        return {'horizon':horizon,'delta':delta,'error_cap':error_cap,'mode':mode,'max_expected_samples':primal,'state_metrics':agg,
                'dual':{'lambda':lam,'gamma':gamma,'w':w,'minimum_weighted_value':v,'bound':dual},
                'mixture':[{'weight':ww[ii],'policy':policies[j],'metrics':ms[j]} for ii,j in enumerate(support)],'columns':len(policies)}
    raise RuntimeError('cost column cap')

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--horizon',type=int,default=3);a.add_argument('--delta',default='1/50');a.add_argument('--objective',default='minimax');a.add_argument('--risk',default='state');a.add_argument('--mode',default='free');a.add_argument('--price',default='1/50');a.add_argument('--output',default='probe.json');args=a.parse_args()
    r=solve(args.horizon,F(args.delta),args.objective,args.risk,F(args.price),args.mode)
    Path(__file__).with_name(args.output).write_text(json.dumps(encode(r),indent=2)+'\n')
    print(json.dumps(encode({k:v for k,v in r.items() if k!='mixture'})))
