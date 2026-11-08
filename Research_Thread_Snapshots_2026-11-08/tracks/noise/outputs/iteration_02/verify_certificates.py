"""Standard-library independent verification of saved primal/dual certificates.
Does not import frontier.py, SciPy, SymPy, or any inherited code.
Uses integer likelihood numerators and all RF-legal carriers in the dual DP.
"""
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import json,time
ROOT=Path(__file__).parent
BITS=((0,1,1,0),(1,1,0,0));LABEL=(0,1,2,0)
def legal(bits,c):
    if c&1 and c&8:return bits[0]<=bits[3]
    if c&1 and bits[0]:return all(bits[h] for h in range(4) if c>>h&1)
    if c&8 and not bits[3]:return all(not bits[h] for h in range(4) if c>>h&1)
    return True
ACT=tuple((e,c) for e in range(2) for c in range(1,16) if legal(BITS[e],c))
def read(name):return json.loads((ROOT/name).read_text())
def vec(xs):return tuple(F(x) for x in xs)
def tree(p):return tuple(tree(x) if isinstance(x,list) else x for x in p)
@lru_cache(None)
def evaluate(p,h,failed=False):
    if p[0]=='stop':return F(failed),F(p[1]!=LABEL[h]),F(0)
    _,e,c,a,b=p;e=('q','r').index(e)
    out=[F(0),F(0),F(1)]
    for y,ch in enumerate((a,b)):
        z=evaluate(ch,h,failed or not(c>>h&1));prob=F(4 if BITS[e][h]==y else 1,5)
        for i in range(3):out[i]+=prob*z[i]
    return tuple(out)
def lower(N,term,sample,penalty,mode):
    @lru_cache(None)
    def step(n,l,d):
        v=min(sum(term[h]*l[h]*(LABEL[h]!=j) for h in range(4)) for j in range(3))
        if not n:return v
        for e,c in ACT:
            if mode=='ppr' and any(200*l[h]>sum(l) and not(c>>h&1) for h in range(4)):continue
            if mode=='gate':
                live=sum(l[h] for h in range(4) if d>>h&1)
                bad=sum(l[h] for h in range(4) if d>>h&1 and not(c>>h&1))
                if 50*bad>live:continue
            z=sum(sample[h]*l[h] for h in range(4))+sum(penalty[h]*l[h] for h in range(4) if d>>h&1 and not(c>>h&1))
            for y in (0,1):z+=step(n-1,tuple(l[h]*(4 if BITS[e][h]==y else 1) for h in range(4)),d&c)/5
            v=min(v,z)
        return v
    return step(N,(1,)*4,15)
def conditional_audit(p,l=(F(1),)*4,d=15):
    if p[0]=='stop':return F(0),0
    live=sum(l[h] for h in range(4) if d>>h&1)
    rho=sum(l[h]*evaluate(p,h)[0] for h in range(4) if d>>h&1)/live if live else F(0)
    worst,count=rho,1
    _,e,c,a,b=p;e=('q','r').index(e)
    for y,ch in enumerate((a,b)):
        nxt=tuple(l[h]*F(4 if BITS[e][h]==y else 1,5) for h in range(4))
        r,n=conditional_audit(ch,nxt,d&c);worst=max(worst,r);count+=n
    return worst,count
COUNT=0;NODES=0
def check(r):
    global COUNT,NODES
    if r.get('infeasible'):check(r['minimum_error_certificate']);assert F(r['minimum_error_certificate']['objective'])>F(r['error_cap']);return
    N=r['horizon'];delta=F(r['delta']);mode=r.get('mode','free')
    cost='max_expected_samples' in r
    dd=r['dual'];w=vec(dd['w']);lam=vec(dd['lambda']);assert sum(w)==1 and min((*w,*lam))>=0
    gamma=vec(dd['gamma']) if cost else w
    price=F(r.get('price','0'));sample=w if cost else tuple(price*x for x in w)
    assert min(gamma)>=0
    v=lower(N,gamma,sample,lam,mode);assert v==F(dd['minimum_weighted_value'])
    bound=v-delta*sum(lam)-(F(r['error_cap'])*sum(gamma) if cost else 0)
    assert bound==F(dd['bound'])
    agg=[[F(0)]*3 for _ in range(4)];total=F(0)
    for m in r['mixture']:
        weight=F(m['weight']);assert weight>=0;total+=weight;p=tree(m['policy'])
        for h in range(4):
            vals=evaluate(p,h);assert vals==vec(m['metrics'][h])
            for k in range(3):agg[h][k]+=weight*vals[k]
        if mode=='gate':
            worst,nodes=conditional_audit(p);assert worst<=F(1,50);NODES+=nodes
    assert total==1 and tuple(map(tuple,agg))==tuple(vec(row) for row in r['state_metrics'])
    risks=[a[0] for a in agg]
    assert (sum(risks)/4 if r.get('risk_type')=='bayes' else max(risks))<=delta
    if cost:
        assert max(a[1] for a in agg)<=F(r['error_cap'])
        value=max(a[2] for a in agg);assert value==F(r['max_expected_samples'])
    else:
        loss=[a[1]+price*a[2] for a in agg]
        value=sum(loss)/4 if r['objective_type']=='bayes' else max(loss)
        assert value==F(r['objective'])
    assert value==bound;COUNT+=1
def main():
    start=time.perf_counter()
    for f in ('contract_comparison.json','fixed_error_costs.json'):
        for r in read(f):check(r)
    for f in ('risk_curve_n3.json','cost_curve_n3.json'):
        data=read(f)
        for r in data['knots']:check(r)
        for seg in data['segments']:
            a,b=F(seg['left']),F(seg['right']);intercept,slope=F(seg['intercept']),F(seg['slope'])
            dd=seg['dual'];lam=vec(dd['lambda'])
            if f.startswith('risk'):
                assert slope==-sum(lam) and intercept==F(dd['minimum_weighted_value'])
            else:assert slope==-sum(vec(dd['gamma'])) and intercept==F(dd['minimum_weighted_value'])-F(data['risk_cap'])*sum(lam)
            for x in (a,b):
                rs=[r for r in data['knots'] if F(r.get('delta') if f.startswith('risk') else r['error_cap'])==x]
                assert rs and F(rs[0].get('objective',rs[0].get('max_expected_samples')))==intercept+slope*x
    result={'exact_primal_dual_certificates':COUNT,'conditional_nodes_checked':NODES,'all_legal_carriers_used':len(ACT),'seconds':time.perf_counter()-start,'status':'PASS'}
    (ROOT/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
