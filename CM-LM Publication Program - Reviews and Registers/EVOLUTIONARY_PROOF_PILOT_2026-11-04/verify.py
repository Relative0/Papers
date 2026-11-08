"""Exact rational regression checks; run with Python 3.10+; no dependencies."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

C = F(1, 2)
counts = {}
def check(group, condition):
    assert condition, group
    counts[group] = counts.get(group, 0) + 1

def T(x, y):
    if max(x, y) <= C:
        return 2*x*y
    if min(x, y) >= C:
        return C + 2*(x-C)*(y-C)
    return min(x, y)

def safe(x, y):
    return 2*x*y if max(x, y) <= C else min(x, y)

def S(x, y):
    return 1-T(1-x, 1-y)

def q(x):
    assert x != C
    return int(x > C)

def ordinal(x,y,b):
    for lo,hi in [(F(0),C),(C,b),(b,F(1))]:
        if lo<=x<=hi and lo<=y<=hi:
            return lo+(x-lo)*(y-lo)/(hi-lo)
    return min(x,y)

grid = [F(i, 12) for i in range(13)]
away = [x for x in grid if x != C]
for op in (T, safe):
    for x, y, z in product(grid, repeat=3):
        check('associativity', op(op(x,y),z) == op(x,op(y,z)))
    for x,y in product(grid, repeat=2):
        check('commutativity_bounds', op(x,y)==op(y,x) and 0<=op(x,y)<=min(x,y))
        check('unit', op(x,F(1))==x)
    for x,y in product(away, repeat=2):
        check('threshold', op(x,y)!=C and q(op(x,y))==(q(x)&q(y)))
        dual=1-op(1-x,1-y)
        check('dual_threshold', dual!=C and q(dual)==(q(x)|q(y)))

for x,y in product(away, repeat=2):
    m=2*abs(x-C)*2*abs(y-C)
    check('margin_product_bound', 2*abs(T(x,y)-C)>=m and 2*abs(S(x,y)-C)>=m)
for e in [F(7,12),F(2,3),F(3,4),F(5,6),F(1)]:
    dom=[x for x in grid if x<=1-e or x>=e]
    for x,y in product(dom,repeat=2):
        check('safe_barrier', abs(safe(x,y)-C)>=e-C)

trajectories=[]
for x0,y0 in [(F(3,5),F(3,5)),(F(3,4),F(3,4)),(F(4,5),F(9,10))]:
    x,y=x0,y0
    k=2*x+2*y-2
    radius=max(F(0),x0+y0-F(3,2))
    for t in range(7):
        r,s=2*x-1,2*y-1
        check('coupled_invariant', r+s==k)
        check('coupled_bits', q(x)==q(y)==1)
        check('coupled_radius', min(x-C,y-C)>=radius)
        nx,ny=T(x,y),S(x,y)
        check('coupled_recurrence', 2*nx-1==r*s and 2*ny-1==r+s-r*s)
        x,y=nx,ny
    trajectories.append({'initial':[str(x0),str(y0)], 'k':str(k), 'proved_uniform_radius':str(radius)})

for a in [F(3,5),F(3,4),F(9,10)]:
    x=a
    for t in range(9):
        check('self_feedback_formula', x==C+(2*a-1)**(2**t)/2)
        x=T(x,x)

# Rational inputs with different even-time threshold countdowns.
def dyn(z):
    x,y=z
    return (y*y,x)
traces=[]
for r in [F(3,5),F(4,5),F(9,10),F(19,20),F(39,40)]:
    z=(r,r); word=[]
    for t in range(13):
        word.append(tuple(q(x) for x in z))
        z=dyn(z)
    traces.append(tuple(word))
check('distinct_future_traces',len(set(traces))==len(traces))
check('one_step_nonclosure', tuple(map(q,dyn((F(3,5),F(3,5))))) != tuple(map(q,dyn((F(3,5),F(9,10))))))
check('residuum_boundary_value', T(F(2,5),F(1,4))==F(1,5))
check('residuum_above_boundary', all(T(F(2,5),z)>F(1,5) for z in grid if z>F(1,4)))
check('soft_pairing_failure', F(0)!=F(1,2)*F(1,2))
for b in [F(7,10),F(4,5)]:
    for x,y in product(away,repeat=2):
        v=ordinal(x,y,b)
        check('switched_gate_cut',v!=C and q(v)==(q(x)&q(y)))
    x=F(9,10)
    for t in range(7):
        check('individual_switch_barrier',x>=b)
        x=ordinal(x,x,b)
    for e in [F(0),C,b,F(1)]:
        check('ordinal_idempotents',ordinal(e,e,b)==e)
x=F(9,10)
for t in range(10):
    b=[F(7,10),F(4,5)][t%2]
    nx=ordinal(x,x,b)
    check('alternating_exact_decrease', C<nx<=x and q(nx)==1)
    x=nx
check('alternation_breaks_individual_barriers',x<F(7,10))
# A shared barrier survives across two different graded laws.
for x,y in product([F(0),F(1,5),F(4,5),F(9,10),F(1)],repeat=2):
    for op in [safe,lambda u,v:ordinal(u,v,F(4,5))]:
        check('shared_library_barrier',abs(op(x,y)-C)>=F(3,10))
out={'status':'PASS','assertions':sum(counts.values()),'groups':counts,'coupled_examples':trajectories,
     'limits':'Finite exact regression checks; arbitrary-domain claims rely on proof_pilot.tex. No prior-art certification.'}
Path(__file__).with_name('verification_results.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))
