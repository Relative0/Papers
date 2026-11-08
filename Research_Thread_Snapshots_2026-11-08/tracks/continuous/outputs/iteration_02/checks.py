"""Iteration 02: bounded exact CPU checks, Python 3.10+, no dependencies.
Run python checks.py --output NEW_FILENAME.json. Existing outputs are preserved.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb
from pathlib import Path
import argparse, hashlib, json, time

D, W, A = F(1,10), F(1,20), F(1,2)
U = (-1,0,1)

def ceil(x): return -((-x.numerator)//x.denominator)
def labels(lo,hi,closed=False):
    return (1,) if lo>=0 else (0,) if hi<0 or (hi==0 and not closed) else (0,1)
def cover(lo,hi,closed,eta):
    left = -2 + ((lo+2)//eta)*eta
    right = -2 + (min(int(4/eta), (hi+2)//eta+1) if closed else ceil((hi+2)/eta))*eta
    return left,right,right==2
def advance(interval,u):
    lo,hi,closed=interval
    return A*lo+A*u-W,A*hi+A*u+W,closed
def band(word):
    c=0
    out=[]
    for k,u in enumerate(word):
        c-=2**k*u
        rho=D*(2**(k+1)-1)
        out.append((F(c)-rho,F(c)+rho))
    return out
def exact_word(interval,word):
    result=[]
    for u in word:
        interval=advance(interval,u)
        result.append(labels(*interval))
    return tuple(result)
def grid_word(interval,word,eta):
    interval=cover(*interval,eta)
    result=[]
    for u in word:
        interval=cover(*advance(interval,u),eta)
        result.append(labels(*interval))
    return tuple(result)

def midpoint_row(x,u,eta):
    n=int(4/eta)
    lo,hi=A*x+A*u-W,A*x+A*u+W
    first=max(0,int((lo+2)//eta))
    last=min(n-1,int((hi+2)//eta))
    out={}
    for j in range(first,last+1):
        g=-2+j*eta
        v=max(F(0),min(hi,g+eta)-max(lo,g))/(2*W)
        if v: out[j]=v
    assert sum(out.values())==1
    return out
def tv(p,q):
    return sum(abs(p.get(j,F(0))-q.get(j,F(0))) for j in p.keys()|q.keys())/2

def integral(poly,lo,hi):
    return sum(c*(hi**(i+1)-lo**(i+1))/(i+1) for i,c in enumerate(poly))
def shifted(poly,m,b):
    out=[F(0)]*len(poly)
    for i,c in enumerate(poly):
        for j in range(i+1): out[j]+=c*comb(i,j)*m**j*b**(i-j)
    return out
def positive_density_step(pieces):
    """Exact killed density under u=0: retain only paths with all q's positive.
    Previous support lies in [0,2W). New density is tail integral / (2W).
    Piecewise polynomial coefficients are ascending powers of x.
    """
    mass=sum(integral(p,l,r) for l,r,p in pieces)
    out=[(F(0),W,[mass/(2*W)])]
    tail=mass
    for l,r,p in pieces:
        tail-=integral(p,l,r)
        ant=[F(0)]+[c/F(i+1) for i,c in enumerate(p)]
        substituted=shifted(ant,F(2),-2*W)
        new=[-c/(2*W) for c in substituted]
        new[0]+=(tail+sum(c*r**i for i,c in enumerate(ant)))/(2*W)
        out.append((W+l/2,W+r/2,new))
    return out

def main():
    start=time.perf_counter()
    eta=F(1,20)
    case=[(F(-9,5),F(-6,5),False),(F(-4,5),F(1,5),False),(F(17,10),F(9,5),False)]
    word=(1,-1,0)
    words=[exact_word(b,word) for b in case]
    assert words==[((0,),(0,),(0,)),((1,),(0,),(0,)),((1,),(1,),(1,))]
    assert [grid_word(b,word,eta) for b in case]==words
    coarse=[grid_word(b,word,F(1,8)) for b in case]
    assert (0,1) in coarse[2]
    # Entire admissible initial domain compared under restricted signatures.
    reps=[F(-3,2),F(0),F(7,4)]
    targets=['000','100','111']
    @lru_cache(None)
    def depth(indices,library):
        if len({targets[i] for i in indices})==1: return 0
        values=[]
        for r in library:
            b0=tuple(i for i in indices if reps[i]<r)
            b1=tuple(i for i in indices if reps[i]>=r)
            if b0 and b1:
                a,b=depth(b0,library),depth(b1,library)
                if a is not None and b is not None: values.append(1+max(a,b))
        return min(values) if values else None
    assert depth((0,1,2),(F(-1),F(1)))==2
    assert depth((0,1,2),(F(-1),)) is None
    x=F(17,10); obstruction=[x]
    for u in word:
        x=A*x+A*u-W; obstruction.append(x)
    assert x==0
    assert (A*x-W,A*x+W)==(-W,W)

    # Compare every initial cell and all control words through depth 6,
    # exact interval oracle vs repeatedly covered cell interval.
    nodes=0
    def compare(exact,abstract,remaining):
        nonlocal nodes
        nodes+=1
        assert labels(*exact)==labels(*abstract)
        if remaining:
            for u in U:
                compare(advance(exact,u),cover(*advance(abstract,u),eta),remaining-1)
    for j in range(80):
        initial=(-2+j*eta,-2+(j+1)*eta,j==79)
        compare(initial,initial,6)

    # Every possible ordered labeling of 2..8 ordered atoms, and all threshold
    # sublibraries: exact search agrees with feasibility and ceil(log2 K).
    tree_cases=0
    for n in range(2,9):
        for label_cuts_bits in range(1<<(n-1)):
            labels_n=[0]
            for i in range(n-1): labels_n.append(labels_n[-1]+((label_cuts_bits>>i)&1))
            required={i+1 for i in range(n-1) if labels_n[i]!=labels_n[i+1]}
            K=len(set(labels_n))
            for lib_bits in range(1<<(n-1)):
                lib=tuple(i+1 for i in range(n-1) if (lib_bits>>i)&1)
                @lru_cache(None)
                def solve(i,j):
                    if labels_n[i]==labels_n[j]: return 0
                    vals=[]
                    for cut in lib:
                        if i<cut<=j:
                            a,b=solve(i,cut-1),solve(cut,j)
                            if a is not None and b is not None: vals.append(1+max(a,b))
                    return min(vals) if vals else None
                value=solve(0,n-1)
                expected=(K-1).bit_length() if required.issubset(lib) else None
                assert value==expected
                tree_cases+=1

    # Stochastic kernel: exact TV supremum on each cell, every action.
    # Piecewise affine row functions: enumerate endpoints and all support-end
    # crossings of cell boundaries. TV is convex on each affine piece.
    Q={(u,j):midpoint_row(-2+(j+F(1,2))*eta,u,eta) for u in U for j in range(80)}
    eps=F(0); vertices=0
    for u in U:
        for j in range(80):
            lo,hi=-2+j*eta,-2+(j+1)*eta
            points={lo,hi}
            for g in (-2+k*eta for k in range(81)):
                for s in (-W,W):
                    point=2*(g-A*u-s)
                    if lo<point<hi: points.add(point)
            for x in points:
                vertices+=1
                distance=tv(midpoint_row(x,u,eta),Q[u,j])
                assert distance<=F(1,8)
                eps=max(eps,distance)
    assert eps==F(1,8)
    assert tv(midpoint_row(F(0),0,eta),Q[0,40])==eps

    # Exact continuous survival probabilities for the history policy:
    # use u=0 until the first zero sign, then u=1 forever.
    survival=[F(1)]
    density=[(F(0),W,[1/(2*W)])]
    for n in range(1,6):
        survival.append(sum(integral(p,l,r) for l,r,p in density))
        if n<5: density=positive_density_step(density)
    assert survival[1:3]==[F(1,2),F(5,16)]
    # Independent truncated-moment oracle supplied by the fresh AI reviewer.
    moments=[F(1)]+[F(0)]*5
    moment_survival=[F(1)]
    for n in range(5):
        moments=[sum(F(comb(m+1,r))*W**(m+1-r)*A**r*moments[r]
                     for r in range(m+2))/(2*W*(m+1)) for m in range(5-n)]
        moment_survival.append(moments[0])
    assert moment_survival==survival
    # Joint output trace and abstract-state masses, not only endpoint marginals.
    distribution={('1',40):F(1)}
    trace_results=[]
    for n in range(1,6):
        nxt={}
        for (history,j),mass in distribution.items():
            u=1 if '0' in history else 0
            for k,p in Q[u,j].items():
                key=(history+str(int(k>=40)),k)
                nxt[key]=nxt.get(key,F(0))+mass*p
        distribution=nxt
        abstract={}
        for (history,j),mass in distribution.items(): abstract[history]=abstract.get(history,F(0))+mass
        exact={'1'*(n+1):survival[n]}
        for first_zero in range(1,n+1):
            exact['1'*first_zero+'0'+'1'*(n-first_zero)]=survival[first_zero-1]-survival[first_zero]
        assert sum(exact.values())==sum(abstract.values())==1
        actual=tv(exact,abstract); bound=1-(1-eps)**n
        assert actual<=bound
        trace_results.append({'transitions':n,'actual_trace_TV':str(actual),'decimal_TV':float(actual),
                              'uniform_bound':str(bound),'decimal_bound':float(bound),
                              'exact_output_trace_law':{k:str(v) for k,v in exact.items()},
                              'abstract_output_trace_law':{k:str(v) for k,v in abstract.items()}})
    assert trace_results[1]['actual_trace_TV']=='1/8'
    # Nontransitivity within this very stochastic plant, using continuous rows.
    kernel_distance=lambda x,y:min(F(1),abs(x-y)/(4*W))
    assert [kernel_distance(F(0),F(2,25)),kernel_distance(F(2,25),F(4,25)),
            kernel_distance(F(0),F(4,25))]==[F(2,5),F(2,5),F(4,5)]
    # A .1 hysteresis latch currently set to one still has divergent successors.
    assert A*F(1,2)-A < -D and A*F(3,2)-A > D
    return {'status':'PASS','arithmetic':'fractions.Fraction; no floating-point decisions',
            'mandatory_contract':{'controls':word,'restricted_thresholds':[-1,1],
                'initial_components':[[str(l),str(r),'half-open'] for l,r,c in case],
                'robust_words':targets,'minimum_worst_case_queries_batch_and_online':2,
                'batch_missing_upper_threshold':'infeasible','four_step_perfect_sensor_obstruction_path':list(map(str,obstruction)),
                'coarse_eta_1_over_8_predictions':coarse},
            'exact_grid_comparison':{'eta':str(eta),'initial_cells':80,'control_horizon':6,'nodes':nodes,'mismatches':0},
            'ordered_tree_exhaustion':{'max_atoms':8,'cases':tree_cases,'mismatches':0},
            'uniform_noise_quotient':{'eta':str(eta),'rows':len(Q),'piecewise_affine_vertices':vertices,
                                      'sharp_uniform_row_TV':str(eps)},
            'exact_positive_survival':list(map(str,survival)),
            'independent_moment_oracle_agrees':True,
            'history_policy_trace_results':trace_results,
            'runtime_seconds':round(time.perf_counter()-start,6),
            'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--output',type=Path,required=True); args=parser.parse_args()
    if args.output.exists(): raise SystemExit('Refusing to overwrite '+str(args.output))
    result=main()
    with args.output.open('x',encoding='utf-8') as f: json.dump(result,f,indent=2); f.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('history_policy_trace_results',)},indent=2))
    print(json.dumps(result['history_policy_trace_results'][-1],indent=2))
