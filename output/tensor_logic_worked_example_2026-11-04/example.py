"""CM/LM and tensor-rule reference example. Standard library; no external runtime.

Run python example.py. Writes results.json, worlds.csv and learning.csv beside
this file. Dense Boolean-function masks are a tiny exact reference backend,
not a scalable symbolic representation or a Tensor Logic implementation.
"""
from fractions import Fraction as F
from itertools import product, permutations
import csv
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent
WORLDS = list(product((1, 0), repeat=3))
ALL = (1 << len(WORLDS)) - 1
CM_AND = ((1, 0), (0, 0))
CM_OR = ((1, 1), (1, 0))


def mask(fn):
    return sum(int(bool(fn(*w))) << i for i, w in enumerate(WORLDS))


def at(m, w):
    return (m >> WORLDS.index(tuple(w))) & 1


def ring_product(a, b):
    return tuple(tuple((a[i][0] & b[0][j]) ^ (a[i][1] & b[1][j])
                       for j in range(2)) for i in range(2))


def frame(x):
    return ((x, ALL ^ x), (ALL ^ x, x))


def lm_gate(cm, x, y):
    """Formula-ring S_X C S_Y. Upper-left cell equals Theta(X,Y)."""
    lifted = tuple(tuple(ALL if v else 0 for v in row) for row in cm)
    return ring_product(ring_product(frame(x), lifted), frame(y))


def cm_select(cm, x, y):
    u, v = (x, 1-x), (y, 1-y)
    # Actual XOR-AND contraction with one-hot input states.
    return sum(u[i]*cm[i][j]*v[j] for i in range(2) for j in range(2)) % 2


def symbolic_lift(m):
    """Eight polarity slots, each an eight-valuation Boolean formula mask."""
    return tuple(mask(lambda *w: at(m, tuple(wi if pi else 1-wi
                                           for wi,pi in zip(w,pol))))
                 for pol in WORLDS)


def plain_ast(w):
    a,b,c = w
    return int((a and b) or (a and c))


def tensor_rule(w):
    a,b,c = w
    # Paths indexed by y, both using the SAME A event.
    left, right = (a,a), (b,c)
    return int(sum(x*y for x,y in zip(left,right)) > 0)


def wmc(m, p):
    """Independent possible worlds; returns probability and exact derivatives.

    No division by probabilities, so p=0 and p=1 are supported.
    """
    total = F(0)
    grad = [F(0)]*3
    for w in WORLDS:
        if not at(m,w):
            continue
        factors = [pi if bit else 1-pi for pi,bit in zip(p,w)]
        total += math.prod(factors)
        for j in range(3):
            grad[j] += (1 if w[j] else -1)*math.prod(factors[k] for k in range(3) if k != j)
    return total, tuple(grad)


def factored_probability(p):
    a,b,c = p
    return a*(b+c-b*c), (b+c-b*c, a*(1-c), a*(1-b))


def recursive_soft(p):
    a,b,c = p
    return a*b+a*c-a*a*b*c, (b+c-2*a*b*c, a-a*a*c, a-a*a*b)


def train(m, mode, steps=25):
    theta = [math.log(float(p)/(1-float(p))) for p in (F(3,5),F(7,10),F(1,2))]
    records = []
    for step in range(steps+1):
        p = tuple(1/(1+math.exp(-t)) for t in theta)
        q,d = {'lm_exact':lambda x:wmc(m,x), 'plain_exact':factored_probability,
               'recursive_soft':recursive_soft}[mode](p)
        loss = -math.log(q)  # One positive query label; illustration, not learning benchmark.
        records.append((mode,step,*p,q,loss))
        g = [-float(di)*pi*(1-pi)/q for di,pi in zip(d,p)]
        theta = [t-0.1*gi for t,gi in zip(theta,g)]
    return records


def main():
    a,b,c = (mask(lambda *w,j=j: w[j]) for j in range(3))
    u = lm_gate(CM_AND,a,b)[0][0]
    v = lm_gate(CM_AND,a,c)[0][0]
    query_lm = lm_gate(CM_OR,u,v)
    q = query_lm[0][0]
    baseline = mask(lambda a,b,c: (a and b) or (a and c))
    assert q == baseline == (a & (b | c))

    rows=[]
    for w in WORLDS:
        x,y,z=w
        cm_answer=cm_select(CM_OR,cm_select(CM_AND,x,y),cm_select(CM_AND,x,z))
        vals=(plain_ast(w),tensor_rule(w),cm_answer,at(q,w))
        assert len(set(vals))==1
        rows.append((*w,*vals,(x*y+x*z)%2))
    with (OUT/'worlds.csv').open('w',newline='') as f:
        writer=csv.writer(f); writer.writerow(['A','B','C','plain','tensor_rule','CM','LM','wrong_parity']);writer.writerows(rows)

    # Root formula-valued OR LM and all four polarity cells.
    for w in WORLDS:
        x,y=at(u,w),at(v,w)
        assert [[at(cell,w) for cell in row] for row in query_lm] == [
            [int(x or y),int(x or not y)], [int(not x or y),int(not x or not y)]]

    # Global common-frame lift; all-true valuation reconstructs the truth tensor.
    lifted = symbolic_lift(q)
    lu,lv=symbolic_lift(u),symbolic_lift(v)
    assert lifted == tuple(x|y for x,y in zip(lu,lv))
    assert [at(slot,(1,1,1)) for slot in lifted] == [plain_ast(w) for w in WORLDS]
    frame_cases=0
    for perm in permutations(range(3)):
        for flips in product((0,1),repeat=3):
            # Numeric pullback changes reference frame and signed input coordinates.
            pull=lambda w: tuple(w[perm[i]]^flips[i] for i in range(3))
            transformed=mask(lambda *w: at(q,pull(w)))
            for w in WORLDS:
                assert at(transformed,w)==plain_ast(pull(w))
                frame_cases+=1
    # A swap without transport changes this example: A=1,B=0,C=1.
    assert plain_ast((1,0,1)) != plain_ast((0,1,1))

    grid=(F(0),F(1,4),F(1,2),F(3,4),F(1))
    for p in product(grid,repeat=3):
        assert wmc(q,p)==wmc(baseline,p)==factored_probability(p)
    p=(F(3,5),F(7,10),F(1,2))
    exact,dexact=wmc(q,p); soft,dsoft=recursive_soft(p)
    assert exact==F(51,100) and soft==F(297,500) and soft-exact==F(21,250)
    assert dexact==(F(17,20),F(3,10),F(9,50))
    assert dsoft==(F(39,50),F(21,50),F(87,250))

    # Independent centered differences check query-loss gradients in logit space.
    theta=[math.log(float(x)/(1-float(x))) for x in p]
    max_error=0.0
    for fn in (lambda p:wmc(q,p), recursive_soft):
        pp=[1/(1+math.exp(-t)) for t in theta]; val,der=fn(pp)
        analytic=[-float(d)*x*(1-x)/val for d,x in zip(der,pp)]
        for j in range(3):
            def loss(delta):
                tt=theta.copy();tt[j]+=delta
                return -math.log(fn([1/(1+math.exp(-t)) for t in tt])[0])
            numeric=(loss(1e-5)-loss(-1e-5))/2e-5
            max_error=max(max_error,abs(numeric-analytic[j]))
    assert max_error<1e-8
    traces={mode:train(q,mode) for mode in ('lm_exact','plain_exact','recursive_soft')}
    for left,right in zip(traces['lm_exact'],traces['plain_exact']):
        assert all(abs(x-y)<1e-12 for x,y in zip(left[2:],right[2:]))
    assert all(trace[-1][-1]<trace[0][-1] for trace in traces.values())
    with (OUT/'learning.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['mode','step','p_A','p_B','p_C','query_value','own_loss'])
        for trace in traces.values():writer.writerows(trace)

    result={'status':'PASS','boolean_worlds':8,'signed_frame_valuation_cases':frame_cases,
            'probability_and_gradient_grid_cases':125,'root_LM_cells_checked':32,
            'exact_probability':str(exact),'soft_probability':str(soft),'gap':str(soft-exact),
            'exact_probability_gradient':list(map(str,dexact)), 'soft_probability_gradient':list(map(str,dsoft)),
            'max_logit_loss_finite_difference_error':max_error,
            'exact_CM_LM_and_plain_learning_agree':True,
            'learning_initial_and_final':{k:[v[0],v[-1]] for k,v in traces.items()},
            'truth_tensor_true_first':[at(q,w) for w in WORLDS],
            'global_LM_formula_cells':8,'truth_bits_per_formula_in_reference_backend':8,
            'limitations':['finite nonrecursive reference example','no Tensor Logic runtime dependency',
                           'dense extensional formula backend','no external-system benchmark',
                           'single positive label does not identify three fact parameters']}
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
