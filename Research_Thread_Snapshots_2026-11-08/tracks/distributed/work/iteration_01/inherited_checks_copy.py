"""Independent exact checks for the B-Theory review. Standard library only.
Not the site's benchmark code; no external source code is executed.
"""
from fractions import Fraction as F
from itertools import product
from math import log2, comb, exp
import json
from pathlib import Path

def bitprob(x,p): return p if x else 1-p
def update(b,x,eta):
    w=[b[j]*(1-eta if j==x else eta) for j in range(2)]
    return [v/sum(w) for v in w]
def hazard(b): return [F(3,4)*b[0]+F(1,4)*b[1],F(1,4)*b[0]+F(3,4)*b[1]]
def guess(b): return int(b[1]>b[0])

def r4():
    out={p:{k:F(0) for k in ['loss','brier','recovery_numerator','both_fail_numerator']} for p in ['bayesian','keep_initial','two_contradictions']}
    total=F(0); shock_mass=F(0); count=0
    for theta,probe_noise,shock,errors in product(range(2),product(range(2),repeat=3),range(2),product(range(2),repeat=3)):
        weight=F(1,2)*bitprob(shock,F(1,4))
        for e in probe_noise: weight*=bitprob(e,F(1,5))
        for e in errors: weight*=bitprob(e,F(1,10))
        total+=weight; shock_mass+=weight*shock; count+=1
        initial=[F(1,2),F(1,2)]
        for e in probe_noise: initial=update(initial,theta^e,F(1,5))
        for name in out:
            b=initial[:]; contradictions=0; failures=[]; estimates=[]
            for t in range(3):
                if t==1 and name!='keep_initial': b=hazard(b)
                true_theta=theta^(shock if t>=1 else 0)
                est=guess(b); estimates.append(est)
                residual=true_theta^errors[t]
                failure=int(est!=residual); failures.append(failure)
                q=F(9,10)*max(b)+F(1,10)*min(b)
                out[name]['loss']+=weight*F(failure,3)
                out[name]['brier']+=weight*(q-(1-failure))**2/3
                if name=='bayesian': b=update(b,residual,F(1,10))
                elif name=='two_contradictions':
                    contradictions=contradictions+1 if residual!=est else 0
                    if contradictions>=2: b=b[::-1]; contradictions=0
            if shock:
                recovery=next((t-1 for t in [1,2] if estimates[t]==(theta^1)),2)
                out[name]['recovery_numerator']+=weight*recovery
                out[name]['both_fail_numerator']+=weight*int(failures[1] and failures[2])
    assert total==1 and shock_mass==F(1,4) and count==256
    for row in out.values():
        row['shock_recovery']=row.pop('recovery_numerator')/shock_mass
        row['shock_both_fail']=row.pop('both_fail_numerator')/shock_mass
        row['probe_cost']=F(9,100)
    assert out['bayesian']['loss']==F(4285,18750)
    assert out['keep_initial']['loss']==F('0.2888')
    assert out['two_contradictions']['loss']==F('0.268992')
    return {'enumerated_paths':count,'targets':'eliminated analytically by XOR cancellation; equivalent to 2048 paths including target bits', 'policies':out}

def entropy(ps): return -sum(float(p)*log2(float(p)) for p in ps if p)

def other_checks():
    # Fair binary body theta and environmental bit w; passive parity r.
    states=list(product(range(2),repeat=2))
    fibers={r:[s for s in states if s[0]^s[1]==r] for r in [0,1]}
    assert all({s[0] for s in f}=={0,1} for f in fibers.values())
    assert all(len({(s[0]^s[1],s[1]) for s in states})==4 for _ in [0])
    eps=F(1,5)
    majority_error=3*eps**2*(1-eps)+eps**3
    assert majority_error==F(13,125)
    # One uncertain actuator, noisy diagnostic eps=.2 and execution noise=.1.
    after_probe_error=eps*F(9,10)+(1-eps)*F(1,10)
    assert after_probe_error==F(13,50)
    net=F(1,2)-after_probe_error-F(3,100)
    assert net==F(21,100)
    # Exact posterior for the site's worked path.
    b=[F(1,2),F(1,2)]
    for z in [0,0,1]: b=update(b,z,F(1,5))
    assert b==[F(4,5),F(1,5)]
    b=update(b,0,F(1,10)); assert b==[F(36,37),F(1,37)]
    b=hazard(b); assert b==[F(109,148),F(39,148)]
    b=update(b,1,F(1,10)); assert b[1]==F(351,460)
    # CM input-frame witness: implication XOR transposed implication = XOR.
    implication=[[1,0],[1,1]]
    result=[[implication[i][j]^implication[j][i] for j in range(2)] for i in range(2)]
    assert result==[[0,1],[1,0]]
    # Positive observation open counts: one coordinate 3; two 6; signed both 16.
    def generated_opens(tests):
        sets={frozenset(),frozenset(states)}|{frozenset(s for s in states if f(s)) for f in tests}
        while True:
            new=sets|{a|b for a in sets for b in sets}|{a&b for a in sets for b in sets}
            if new==sets:return len(sets)
            sets=new
    counts=[generated_opens(fs) for fs in [[lambda s:s[0]], [lambda s:s[0],lambda s:s[1]], [lambda s:s[0],lambda s:s[1],lambda s:not s[0],lambda s:not s[1]]]]
    assert counts==[3,6,16]
    # Classical M1 descent count on four states, measured directly.
    descend=0
    for images in product(states,repeat=4):
        T=dict(zip(states,images))
        descend+=all(T[x][0]==T[y][0] for x in states for y in states if x[0]==y[0])
    assert descend==64
    # New review example: endpoints a,z, middle antichain x,y.
    queries={'q':(0,1,1,0),'r':(1,1,0,0),'s':(0,1,0,0)}
    def legal(S,q):
        if 0 in S and 3 in S:return q[0]<=q[3]
        if 0 in S:return q[0]==0 or all(q[i]==1 for i in S)
        if 3 in S:return q[3]==1 or all(q[i]==0 for i in S)
        return True
    assert legal(set(range(4)),queries['q'])
    assert not legal(set(range(4)),queries['r'])
    assert legal({1,2},queries['r'])
    assert legal(set(range(4)),queries['s'])
    assert queries['q'][1]==queries['q'][2]
    # Every finite binary word up to length 8 has positive likelihood everywhere.
    tested=0
    for length in range(9):
        for history in product(range(2),repeat=length):
            b=[F(1,4)]*4
            for y in history:
                b=[b[i]*(1-eps if y==queries['q'][i] else eps) for i in range(4)]
                b=[v/sum(b) for v in b]
            assert all(v>0 for v in b) and b[1]==b[2]
            tested+=1
    majority21=sum(F(comb(21,k))*eps**k*(1-eps)**(21-k) for k in range(11,22))
    noisy={'queries_in_order_a_x_y_z':queries,'positive_support_histories_checked_through_length_8':tested,'two_test_21_repeats_hoeffding_union_bound':2*exp(-2*21*.3**2),'one_test_21_repeats_exact_majority_error':majority21,'two_test_union_bound_using_exact_errors':2*majority21}
    return {'passive_parity_fibers':fibers,'noisy_majority_error_three_probes':majority_error,'single_probe_action_error':after_probe_error,'single_probe_net_value_at_cost_003':net,'cm_alignment_result':result,'positive_open_counts':counts,'deterministic_descending_maps_of_256':descend,'noisy_admissibility_example':noisy}

def serial(x):
    if isinstance(x,F): return {'exact':str(x),'decimal':float(x)}
    raise TypeError(type(x).__name__)

result={'r4_independent_enumeration':r4(),'additional_checks':other_checks()}
Path('mathematical-checks.json').write_text(json.dumps(result,indent=2,default=serial),encoding='utf-8')
print(json.dumps(result,indent=2,default=serial))
