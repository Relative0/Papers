"""Exact bounded corroboration for iteration 02; Python standard library only."""
from collections import defaultdict, deque
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import json
import time

ROOT = Path(__file__).resolve().parents[1]
X = ((0,0),(0,1),(1,0),(1,1))
MAIN = ((1,0),(0,1),(1,1))

def step(x,e,table):
    if e=='A': return '_',(0,x[1])
    if e=='W': return '_',(x[0],0)
    return table[X.index(x)],x

def partitions(n):
    def rec(s):
        if len(s)==n: yield s; return
        for a in range(max(s)+2): yield from rec(s+(a,))
    yield from rec((0,))

def risk(origins,prior,label,signal):
    cells=defaultdict(lambda:defaultdict(F))
    for i,h in enumerate(origins): cells[signal(h)][label[i]]+=prior[i]
    return 1-sum(max(d.values()) for d in cells.values())

def solver(origins,prior,table,labels,depth,costs=None,exact=(),soft=None):
    costs=costs or dict(A=F(0),W=F(0),T=F(0))
    soft=soft if soft is not None else (F(1),)*len(labels)
    @lru_cache(None)
    def visit(b,n):
        value=None
        if all(x==(0,0) for h,x,p in b):
            if all(len({labels[j][h] for h,x,p in b})==1 for j in exact):
                value=F(0)
                for j,lab in enumerate(labels):
                    counts=defaultdict(F)
                    for h,x,p in b:counts[lab[h]]+=p
                    value+=soft[j]*(1-max(counts.values()))
        if n:
            for e in ('A','W','T'):
                branches=defaultdict(list)
                for h,x,p in b:
                    y,xn=step(x,e,table);branches[y].append((h,xn,p))
                v=costs[e]
                for branch in branches.values():
                    mass=sum(p for h,x,p in branch)
                    child=tuple((h,x,p/mass) for h,x,p in branch)
                    cv=visit(child,n-1)
                    if cv is None:break
                    v+=mass*cv
                else:
                    if value is None or v<value:value=v
        return value
    return visit(tuple((i,h,prior[i]) for i,h in enumerate(origins)),depth)

def axis_check():
    cases=equality_checks=0
    for table in product((0,1),repeat=4):
        for mask in range(1,16):
            s=tuple(x for i,x in enumerate(X) if mask>>i&1)
            if len({table[X.index(x)] for x in s})!=1:continue
            p=(F(1,len(s)),)*len(s)
            for lab in partitions(len(s)):
                errors=[]
                for e in ('A','W'):
                    q=lambda h:table[X.index(step(h,e,table)[1])]
                    image=lambda h:step(h,e,table)[1]
                    re=risk(s,p,lab,q);ge=risk(s,p,lab,image);errors.append(re)
                    # Equality iff shared maximizing labels on each probe-output cell.
                    by_x=defaultdict(lambda:defaultdict(F))
                    for h,pr,l in zip(s,p,lab):by_x[image(h)][l]+=pr
                    grouped=defaultdict(list)
                    for x,weights in by_x.items():
                        grouped[table[X.index(x)]].append({l for l,v in weights.items() if v==max(weights.values())})
                    common=all(bool(set.intersection(*sets)) for sets in grouped.values())
                    assert (re==ge)==common
                    assert re>=ge
                    equality_checks+=1
                actual=solver(s,p,table,(lab,),4)
                assert actual==min(errors),(table,s,lab,actual,errors)
                exact=solver(s,p,table,(lab,),4,exact=(0,),soft=(F(0),))
                assert (exact is not None)==(min(errors)==0)
                cases+=1
    return {'axis_formula_and_exact_criterion_cases':cases,'oracle_equality_cases':equality_checks}

def cost_check():
    table=(1,0,0,0);I=(1,0,1);Q=(1,0,0)
    n=0;soft_n=0
    for weights in ((1,1,1),(1,2,3),(3,1,2),(2,5,1)):
        p=tuple(F(w,sum(weights)) for w in weights)
        for a,w,d in ((F(1),F(2),F(1)),(F(1),F(2),F(1,4)),(F(3,2),F(2,3),F(1,2))):
            cost=dict(A=a,W=w,T=d)
            ca=a+d+(1-p[0])*w;cw=w+d+(1-p[1])*a;cd=a+w
            for flags,expected in (((),min(cd,ca,cw)),((0,),cw),((1,),ca),((0,1),None)):
                actual=solver(MAIN,p,table,(I,Q),5,cost,exact=flags,soft=(F(0),F(0)))
                assert actual==expected,(weights,cost,flags,actual,expected)
                n+=1
            for li,lq in product((F(0),F(1,2),F(1),F(2)),repeat=2):
                expected=min(cd+li*min(p[1],1-p[1])+lq*min(p[0],1-p[0]),
                             ca+li*min(p[1],p[2]),cw+lq*min(p[0],p[2]))
                actual=solver(MAIN,p,table,(I,Q),4,cost,soft=(li,lq))
                assert actual==expected
                soft_n+=1
    return {'hard_objective_cases':n,'soft_loss_cases':soft_n}

def constrained_frontier():
    checks=0;rows=[]
    # Check an exact rational mesh of all three-policy mixtures against the formula.
    for ei,eq in product((F(i,12) for i in range(5)),repeat=2):
        feasible=ei+eq>=F(1,3)
        vals=[]
        for na in range(13):
            for nw in range(13-na):
                wa,ww=F(na,12),F(nw,12);wd=1-wa-ww
                ri=(1-ww)/3;rq=(1-wa)/3
                if ri<=ei and rq<=eq:vals.append(3+wa/3+2*ww/3)
        assert bool(vals)==feasible
        value=4-2*ei-eq if feasible else None
        assert (min(vals) if vals else None)==value
        rows.append({'epsilon_I':str(ei),'epsilon_Q':str(eq),'cost':str(value) if value is not None else 'infeasible'})
        checks+=1
    return {'grid_cases':checks,'rows':rows}

def paired_model_equivalence():
    # Complete state (a,m,u0,u1), world is fixed 0; W is an allowed local no-op.
    def transition(x,e):
        a,m,u0,u1=x
        if e=='T':return 1-a,x
        if e=='W':return '_',x
        if e=='R':return '_',(0,1,u0,u1)
        if m:return '_',x
        uj=u0 if e=='r0' else u1
        return '_',(1-uj,1,u0,u1)
    def branches(b,e):
        cells=defaultdict(lambda:defaultdict(F))
        for x,p in b:
            y,xn=transition(x,e);cells[y][xn]+=p
        result={}
        for y,weights in cells.items():
            mass=sum(weights.values())
            result[y]=(mass,tuple(sorted((x,p/mass) for x,p in weights.items())))
        return result
    plus=tuple(((1,0,u,u),F(1,2)) for u in (0,1))
    minus=tuple(((1,0,u,1-u),F(1,2)) for u in (0,1))
    initial=(plus,minus);seen={initial};todo=deque([initial]);edges=0
    while todo:
        bp,bm=todo.popleft()
        for e in ('r0','r1','R','W','T'):
            xp,xm=branches(bp,e),branches(bm,e)
            assert {y:v[0] for y,v in xp.items()}=={y:v[0] for y,v in xm.items()}
            for y in xp:
                pair=(xp[y][1],xm[y][1]);edges+=1
                if pair not in seen:seen.add(pair);todo.append(pair)
    # Complete reachable belief-pair closure, stronger than a finite word cutoff.
    assert len(seen)<100
    cf=[]
    for b in (plus,minus):
        after=branches(b,'r0')['_'][1]
        failure=branches(after,'T')[0][1]
        cf.append(sum(p*x[3] for x,p in failure))
    assert cf==[F(0),F(1)]
    for k in range(11):
        t=F(k,10)
        types={(0,0):t/2,(1,1):t/2,(0,1):(1-t)/2,(1,0):(1-t)/2}
        assert sum(p for (u,v),p in types.items() if u==1)==F(1,2)
        assert sum(p for (u,v),p in types.items() if v==1)==F(1,2)
        assert 2*types[0,1]==1-t
    return {'reachable_paired_beliefs':len(seen),'checked_successor_edges':edges,
            'conditional_counterfactual_endpoints':[str(v) for v in cf],
            'fair_coupling_grid_cases':11,'status':'closed under every allowed action'}

def main():
    start=time.perf_counter()
    out={'date':'2026-11-04','timezone':'Asia/Bangkok','status':'PASS',
         'axis':axis_check(),'cost':cost_check(),'constrained_frontier':constrained_frontier(),
         'paired_models':paired_model_equivalence()}
    assert solver(MAIN,(F(1,3),)*3,(1,0,0,0),(((1,1),(0,0),(1,0)),),4)==F(1,3)
    blind_s=((0,1),(1,1));blind_p=(F(1,2),)*2;blind_label=(0,1)
    assert solver(blind_s,blind_p,(0,1,0,1),(blind_label,),4)==F(1,2)
    assert risk(blind_s,blind_p,blind_label,lambda x:(x[0],0))==0
    out['numerical_example']={'prior':['1/3']*3,'costs':{'A':'1','W':'2','T':'1'},
        'restoration':'3','restoration_exact_Q':'10/3','restoration_exact_I':'11/3',
        'restoration_exact_joint':'infeasible','joint_origin_error_floor':'1/3',
        'world_only_port_oracle_error':'0','world_only_port_actual_error':'1/2'}
    out['elapsed_seconds']=round(time.perf_counter()-start,4)
    path=ROOT/'checks/exact-results.json'
    path.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k!='constrained_frontier'},indent=2))

if __name__=='__main__':main()
