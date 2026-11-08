"""Independent finite exact audit of iteration 02; standard library only."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product, combinations
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
X = ((0,0),(0,1),(1,0),(1,1))

def move(x,e):
    return (0,x[1]) if e=='A' else ((x[0],0) if e=='W' else x)

def partitions(n):
    if n==0:
        yield ()
        return
    def grow(s):
        if len(s)==n:
            yield tuple(s)
        else:
            for v in range(max(s)+2):
                yield from grow(s+[v])
    yield from grow([0])

def evaluate(origins,prior,f,labels,prices,depth=4,exact=False,soft_labels=None,weights=None):
    """Generic finite-horizon enumeration; no repair-order normal form assumed.
    All repairs are silent; probes emit f(current); stopping requires current00.
    Unnormalized per-origin weights are retained to avoid posterior division.
    """
    initial=tuple((h,origins[h],prior[h]) for h in range(len(origins)))
    @lru_cache(None)
    def rec(belief,left):
        mass=sum(p for _,_,p in belief)
        answer=None
        if all(x==(0,0) for _,x,_ in belief):
            possible=not exact or len({labels[h] for h,_,_ in belief})==1
            if possible:
                if soft_labels is None:
                    counts=defaultdict(F)
                    for h,_,p in belief:counts[labels[h]]+=p
                    answer=F(0) if exact else mass-max(counts.values())
                else:
                    answer=F(0)
                    for target,weight in zip(soft_labels,weights):
                        counts=defaultdict(F)
                        for h,_,p in belief:counts[target[h]]+=p
                        answer+=weight*(mass-max(counts.values()))
        if left:
            for e in ('A','W','T'):
                children=defaultdict(list)
                for h,x,p in belief:
                    y=f[x] if e=='T' else 'ack'
                    children[y].append((h,move(x,e),p))
                value=prices[e]*mass
                valid=True
                for child in children.values():
                    v=rec(tuple(child),left-1)
                    if v is None:
                        valid=False
                        break
                    value+=v
                if valid and (answer is None or value<answer):answer=value
        return answer
    return rec(initial,depth)

def main():
    out={}
    # Every Boolean port, every nonempty support on which initial port is constant,
    # and every partition of that support. Costs zero here: exact feasibility.
    criteria=0
    for bits in product((0,1),repeat=4):
        f=dict(zip(X,bits))
        for mask in range(1,16):
            S=tuple(x for i,x in enumerate(X) if mask>>i&1)
            if len({f[x] for x in S})!=1:continue
            for ell in partitions(len(S)):
                axis=False
                for e in ('A','W'):
                    by_output=defaultdict(set)
                    for h,x in enumerate(S):by_output[f[move(x,e)]].add(ell[h])
                    axis |= all(len(ls)==1 for ls in by_output.values())
                result=evaluate(S,(F(1,len(S)),)*len(S),f,ell,{'A':F(0),'W':F(0),'T':F(0)},depth=4,exact=True)
                assert (result is not None)==axis,(bits,S,ell,axis,result)
                criteria+=1
    out['axis_criterion_assertions']=criteria

    equalities=0
    for values in product(range(3),repeat=6):
        rows=(values[:3],values[3:])
        positive=[row for row in rows if sum(row)]
        if not positive:continue
        oracle_correct=sum(max(row) for row in positive)
        actual_correct=max(sum(row[l] for row in positive) for l in range(3))
        common=set(range(3))
        for row in positive:common &= {l for l in range(3) if row[l]==max(row)}
        assert actual_correct<=oracle_correct
        assert (actual_correct==oracle_correct)==bool(common)
        equalities+=1
    out['common_maximizer_equality_assertions']=equalities

    S=((1,0),(0,1),(1,1));f={x:int(x==(0,0)) for x in X}
    I=(1,0,1);Q=(1,0,0);joint=(0,1,2)
    formula_checks=0
    for raw in ((1,1,1),(3,2,1),(1,4,2),(5,1,3)):
        p=tuple(F(i,sum(raw)) for i in raw)
        for a,w in ((F(1),F(2)),(F(3,2),F(1,2))):
            for d in (F(1,10),F(1,3),F(1),F(2)):
                prices={'A':a,'W':w,'T':d}
                want=(min(a+w,a+d+(1-p[0])*w,w+d+(1-p[1])*a),
                      w+d+(1-p[1])*a,a+d+(1-p[0])*w)
                for label,expected,need in ((I,want[0],False),(I,want[1],True),(Q,want[2],True)):
                    # Restoration-only: zero report-loss weights.
                    actual=evaluate(S,p,f,label,prices,exact=need,
                                    soft_labels=None if need else (I,),weights=None if need else (F(0),))
                    assert actual==expected,(p,prices,label,actual,expected)
                    formula_checks+=1
                loss=evaluate(S,p,f,joint,{'A':F(0),'W':F(0),'T':F(0)},depth=4)
                assert loss==min(p)
    out['hard_cost_formula_assertions']=formula_checks
    out['joint_floor_assertions']=32

    uniform=(F(1,3),)*3;prices={'A':F(1),'W':F(2),'T':F(1)}
    soft=0
    for li,lq in product((F(0),F(1,2),F(1),F(3,2),F(2),F(3)),repeat=2):
        actual=evaluate(S,uniform,f,I,prices,soft_labels=(I,Q),weights=(li,lq))
        expected=min(3+(li+lq)/3,F(10,3)+li/3,F(11,3)+lq/3)
        assert actual==expected,(li,lq,actual,expected)
        soft+=1
    out['soft_envelope_assertions']=soft

    # Independent LP vertex enumeration for the constrained mixture frontier.
    # Weights alpha for Atest and omega for Wtest; D weight=1-alpha-omega.
    # Vertices come from intersections of alpha=0,omega=0,alpha+omega=1,
    # alpha=1-3epsQ,omega=1-3epsI. Evaluate all feasible intersections exactly.
    constrained=0
    for ei,eq in product((F(i,30) for i in range(11)),repeat=2):
        lines=((F(1),F(0),F(0)),(F(0),F(1),F(0)),(F(1),F(1),F(1)),
               (F(1),F(0),1-3*eq),(F(0),F(1),1-3*ei))
        candidates=[]
        for (a,b,c),(d,e,g) in combinations(lines,2):
            det=a*e-b*d
            if not det:continue
            aa=(c*e-b*g)/det;ww=(a*g-c*d)/det
            if aa>=0 and ww>=0 and aa+ww<=1 and (1-ww)/3<=ei and (1-aa)/3<=eq:
                candidates.append(3+aa/3+2*ww/3)
        assert bool(candidates)==(ei+eq>=F(1,3))
        if candidates:assert min(candidates)==4-2*ei-eq
        constrained+=1
    out['constrained_frontier_assertions']=constrained

    # Strict additional observational gap: world-only port, initially w=1.
    blind={x:x[1] for x in X};Sb=((0,1),(1,1));pb=(F(1,2),)*2
    blind_risk=evaluate(Sb,pb,blind,(0,1),{'A':F(0),'W':F(0),'T':F(0)},depth=6)
    assert blind_risk==F(1,2)
    assert len({move(x,'W') for x in Sb})==2
    assert len({blind[move(x,'W')] for x in Sb})==1
    out['observational_gap']={'oracle_after_world_repair':'0','actual_risk':'1/2','horizon_checked':6}

    # Explicit persistent response coupling family; first intervention reveals a
    # fair response for every t, whereas the counterfactual conditional varies.
    coupling=[]
    for t in (F(i,10) for i in range(11)):
        pp={(0,0):t/2,(1,1):t/2,(0,1):(1-t)/2,(1,0):(1-t)/2}
        for j in (0,1):
            assert sum(p for u,p in pp.items() if u[j]==1)==F(1,2)
        conditional=sum(p for u,p in pp.items() if u[0]==0 and u[1]==1)/F(1,2)
        assert conditional==1-t
        coupling.append({'t':str(t),'Pr_U1_1_given_U0_0':str(conditional)})
    out['coupling_marginal_assertions']=22
    out['coupling_conditional_assertions']=11
    out['coupling_grid']=coupling
    out['status']='PASS'
    out['limits']='Finite exact corroboration; analytic normal-form arguments establish all-horizon claims. Coupling transcript-law equivalence is proved by first-use analysis; only marginals/conditionals checked here.'
    (ROOT/'independent_results.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
