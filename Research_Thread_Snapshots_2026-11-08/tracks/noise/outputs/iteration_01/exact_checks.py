"""Bounded exact CPU checks for noisy RF carriers, iteration 01.

Python 3.10+, standard library only. Writes exact_results.json beside this file.
No inherited input files are written. A finite-horizon optimum is not an
unbounded-horizon or real-world safety claim.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import comb
from pathlib import Path
import json

H = tuple(range(4))  # a,x,y,z
NAMES = ('a', 'x', 'y', 'z')
FULL = 15
PI = (F(1, 4),) * 4
Q = {'q': (0, 1, 1, 0), 'r': (1, 1, 0, 0)}
LABEL = (0, 1, 2, 0)
EPS = F(1, 5)
PRICE = F(1, 50)
ORDER = {(0, 1), (0, 2), (0, 3), (1, 3), (2, 3)}


def members(mask):
    return tuple(h for h in H if mask >> h & 1)


def names(mask):
    return ''.join(NAMES[h] for h in members(mask))


def mass(b, mask):
    return sum((b[h] for h in members(mask)), F(0))


def legal(bits, mask):
    """Two-ended-antichain local RF criterion, including singleton sets."""
    hs = members(mask)
    a, z = bool(mask & 1), bool(mask & 8)
    if a and z:
        return bits[0] <= bits[3]
    if a:
        return bits[0] == 0 or all(bits[h] == 1 for h in hs)
    if z:
        return bits[3] == 1 or all(bits[h] == 0 for h in hs)
    return True


def complex_on(mask):
    hs = members(mask)
    return frozenset(frozenset(s) for k in (1, 2, 3)
                     for s in combinations(hs, k)
                     if all((u, v) in ORDER for u, v in combinations(s, 2)))


@lru_cache(None)
def relative_collapse(k, target):
    """Exhaustively search elementary collapses fixing the target subcomplex."""
    if k == target:
        return True
    for face in k - target:
        cofaces = [s for s in k if face < s]
        if len(cofaces) != 1:
            continue
        top = cofaces[0]
        if len(top) == len(face) + 1 and top not in target:
            if relative_collapse(k - {face, top}, target):
                return True
    return False


def kernel(e, y, h):
    return 1 - EPS if Q[e][h] == y else EPS


def update(b, e, y):
    weights = tuple(b[h] * kernel(e, y, h) for h in H)
    p = sum(weights)
    return p, tuple(w / p for w in weights)


def maximal_carriers(bits):
    valid = [m for m in range(1, 16) if legal(bits, m)]
    return tuple(m for m in valid if not any(m != n and m & n == m for n in valid))


ACTIONS = tuple((e, c) for e, bits in Q.items() for c in maximal_carriers(bits))
STATS = {'candidates': 0, 'max_frontier': 0}


def prune(rows):
    """Keep all nondominated risk/objective pairs, one policy per equal pair."""
    best_by_risk = {}
    for risk, value, policy in rows:
        old = best_by_risk.get(risk)
        if old is None or value < old[0]:
            best_by_risk[risk] = (value, policy)
    out, best_value = [], None
    for risk in sorted(best_by_risk):
        value, policy = best_by_risk[risk]
        if best_value is None or value < best_value:
            out.append((risk, value, policy))
            best_value = value
    STATS['candidates'] += len(rows)
    STATS['max_frontier'] = max(STATS['max_frontier'], len(out))
    return tuple(out)


@lru_cache(None)
def frontier(b, d, remaining, all_carriers=False):
    scores = [sum((b[h] for h in H if LABEL[h] == label), F(0)) for label in range(3)]
    label = max(range(3), key=lambda l: scores[l])
    rows = [(F(0), 1 - scores[label], ('stop', label))]
    if remaining:
        actions = (tuple((e, c) for e, bits in Q.items() for c in range(1, 16)
                         if legal(bits, c)) if all_carriers else ACTIONS)
        for e, c in actions:
            branches = [update(b, e, y) for y in (0, 1)]
            child = [frontier(by, d & c, remaining - 1, all_carriers) for p, by in branches]
            innovation = mass(b, d & (FULL ^ c))
            for left, right in product(*child):
                risk = innovation + branches[0][0] * left[0] + branches[1][0] * right[0]
                value = PRICE + branches[0][0] * left[1] + branches[1][0] * right[1]
                rows.append((risk, value, ('test', e, c, left[2], right[2])))
    return prune(rows)


def evaluate(policy, h, d=FULL):
    """Independent statewise tree enumeration; risk counted as a union event."""
    if policy[0] == 'stop':
        return (F(h not in members(d)), F(policy[1] != LABEL[h]), F(0))
    _, e, c, left, right = policy
    ans = [F(0), F(0), F(1)]
    for y, child in enumerate((left, right)):
        r, err, cost = evaluate(child, h, d & c)
        p = kernel(e, y, h)
        ans[0] += p * r
        ans[1] += p * err
        ans[2] += p * cost
    return tuple(ans)


def pretty(policy):
    if policy[0] == 'stop':
        return {'report': policy[1]}
    _, e, c, left, right = policy
    return {'test': e, 'carrier': names(c), '0': pretty(left), '1': pretty(right)}


def metrics(policy):
    values = [evaluate(policy, h) for h in H]
    risk, err, samples = [sum((PI[h] * values[h][i] for h in H), F(0)) for i in range(3)]
    return {'risk': risk, 'error': err, 'expected_samples': samples,
            'objective': err + PRICE * samples,
            'statewise': {NAMES[h]: {'risk': values[h][0], 'error': values[h][1],
                                   'expected_samples': values[h][2]} for h in H}}


def lower_hull(rows):
    hull = []
    for row in rows:
        while len(hull) >= 2:
            a, b = hull[-2], hull[-1]
            if (b[1]-a[1]) * (row[0]-b[0]) >= (row[1]-b[1]) * (b[0]-a[0]):
                hull.pop()
            else:
                break
        hull.append(row)
    return hull


def solve_randomized(rows, budget):
    hull = lower_hull(rows)
    choices = [(row[1], [(F(1), row)]) for row in rows if row[0] <= budget]
    for a, b in zip(hull, hull[1:]):
        if a[0] <= budget <= b[0]:
            w = (budget-a[0]) / (b[0]-a[0])
            choices.append(((1-w)*a[1]+w*b[1], [(1-w,a),(w,b)]))
    value, mix = min(choices, key=lambda x: x[0])
    return {'objective': value,
            'mixture': [{'weight': w, 'metrics': metrics(row[2]), 'policy': pretty(row[2])}
                        for w, row in mix if w],
            'hull': [{'risk': r, 'objective': v} for r, v, p in hull]}


@lru_cache(None)
def exhaustive_state_vectors(b, remaining):
    """Independent enumeration with absorbing statewise risk; no D or pruning.

    All terminal MAP reports dominate other reports without changing risk.
    Each result is the vector (union risk, error, samples) for each true h.
    """
    scores = [sum((b[h] for h in H if LABEL[h] == label),F(0)) for label in range(3)]
    label = max(range(3),key=lambda l:scores[l])
    rows = [tuple((F(0), F(LABEL[h] != label), F(0)) for h in H)]
    if remaining:
        for e,c in ACTIONS:
            children = [exhaustive_state_vectors(update(b,e,y)[1],remaining-1) for y in (0,1)]
            for left,right in product(*children):
                vectors = []
                for h in H:
                    k0,k1 = kernel(e,0,h),kernel(e,1,h)
                    r = k0*left[h][0]+k1*right[h][0] if c >> h & 1 else F(1)
                    err = k0*left[h][1]+k1*right[h][1]
                    samples = 1+k0*left[h][2]+k1*right[h][2]
                    vectors.append((r,err,samples))
                rows.append(tuple(vectors))
    return tuple(rows)


def all_checks():
    topology_count = 0
    for bits in product((0, 1), repeat=4):
        for mask in range(1, 16):
            k = complex_on(mask)
            target = frozenset(s for s in k
                               if all(bits[u] <= bits[v] for u, v in combinations(sorted(s), 2)))
            assert legal(bits, mask) == relative_collapse(k, target)
            robust = all(legal(bits, sub) for sub in range(1,16) if sub & mask == sub)
            monotone = all(bits[u] <= bits[v] for u,v in ORDER
                           if mask >> u & 1 and mask >> v & 1)
            assert robust == monotone
            topology_count += 1
    assert maximal_carriers(Q['q']) == (15,)
    assert set(maximal_carriers(Q['r'])) == {3, 6, 12}
    assert legal(Q['q'], FULL) and not legal(Q['q'], 10)  # x,z

    rows = frontier(PI, FULL, 3)
    for risk, value, policy in rows:
        m = metrics(policy)
        assert risk == m['risk'] and value == m['objective']
    budget = F(1, 50)
    best = min((row for row in rows if row[0] <= budget), key=lambda row: row[1])
    det = {'metrics': metrics(best[2]), 'policy': pretty(best[2])}
    random = solve_randomized(rows, budget)
    all_rows = frontier(PI, FULL, 3, True)
    assert [(r,v) for r,v,p in rows] == [(r,v) for r,v,p in all_rows]
    brute = exhaustive_state_vectors(PI,3)
    brute_pairs = []
    for vectors in brute:
        risk = sum((PI[h]*vectors[h][0] for h in H),F(0))
        value = sum((PI[h]*(vectors[h][1]+PRICE*vectors[h][2]) for h in H),F(0))
        brute_pairs.append((risk,value,None))
    brute_frontier = prune(brute_pairs)
    assert [(r,v) for r,v,p in rows] == [(r,v) for r,v,p in brute_frontier]
    frontier_table = []
    for delta in (F(0), F(1,100), F(1,50)):
        drow = min((row for row in rows if row[0] <= delta),key=lambda row:row[1])
        frontier_table.append({'budget':delta,'deterministic':metrics(drow[2]),
                               'randomized':solve_randomized(rows,delta)})

    # A simple comparison policy: q twice, r only after 11, carrier xy.
    stop0 = ('stop', 0)
    gate = ('test', 'r', 6, ('stop', 2), ('stop', 1))
    witness = ('test', 'q', FULL, ('test', 'q', FULL, stop0, stop0),
               ('test', 'q', FULL, stop0, gate))
    wm = metrics(witness)
    assert wm['risk'] == F(1,50) and wm['error'] == F(33,125)
    assert wm['expected_samples'] == F(117,50)

    # Two legal RF gates with informative observations: risk reused.
    bits1, bits2 = (1,1,0,0), (1,0,0,0)
    assert legal(bits1, 7) is False  # a,x,y fails at one endpoint
    # Chain a < x < z: first carrier ax, second xz, query bits 110 and 100.
    # Embedded in diamond with zero y mass only for this elementary example.
    chain_b = (F(1,25), F(91,100), F(0), F(1,20))
    assert legal(bits1, 3) and legal(bits2, 10)
    tail2 = {}
    ledger_expectation = mass(chain_b, 12)
    for y in (0,1):
        weights = tuple(chain_b[h] * (1-EPS if bits1[h] == y else EPS) for h in H)
        p = sum(weights)
        posterior = tuple(w/p for w in weights)
        tail2[str(y)] = mass(posterior, 1)
        assert tail2[str(y)] <= F(1,20)
        ledger_expectation += p * tail2[str(y)]
    recycle = {'chain_prior_a_x_z':[chain_b[0],chain_b[1],chain_b[3]],
               'first_gate_tail':mass(chain_b,12),'second_gate_tail_by_first_answer':tail2,
               'union_failure': mass(chain_b, 9),
               'expected_sum_innovations':ledger_expectation,
               'survival_conditioned_second_hazard': F(4,95)}
    assert recycle['union_failure'] == ledger_expectation == F(9,100)

    # Amplified envelope tree q then, on nominal one, r on carrier xy.
    amplification = []
    for k in (3,21):
        p = sum((F(comb(k,j))*EPS**j*(1-EPS)**(k-j) for j in range(k//2+1,k+1)),F(0))
        amplification.append({'repeats':k,'one_majority_error':p,
                              'max_joint_certificate_or_label_failure':2*p-p*p,
                              'union_bound':2*p,'deterministic_sample_bound':2*k})
    prefix_comparison=[]
    for k in range(1,5):
        b=PI
        for _ in range(k):
            _,b=update(b,'q',1)
        prefix_comparison.append({'screens':k,'Bayes_episode_risk':F(1,2)*EPS**k,
                                  'worst_state_episode_risk':EPS**k,
                                  'conditional_tail':mass(b,9),
                                  'PPR_core_allows_r_at_alpha_002':all(b[h]<=F(1,50)*PI[h] for h in (0,3))})
    assert [x['screens'] for x in prefix_comparison if x['PPR_core_allows_r_at_alpha_002']]==[4]

    # Pointwise Bayesian credibility does not imply statewise protection.
    prior_warning = {'prior': [F(99,100),F(1,100)], 'carrier': [0],
                     'bayes_failure': F(1,100), 'state_1_failure': F(1)}

    # Exact bounded adaptive confidence-sequence coverage by enumerating all
    # 2^8 observation paths under a response-adaptive q/r selection rule.
    alpha, depth = F(1,5), 8
    cs_fail, naive_fail = [], []
    martingale_checks = 0
    for truth in H:
        failure = F(0)
        naive_failure = F(0)
        for ys in product((0,1), repeat=depth):
            b, path_prob, excluded, naive_excluded = PI, F(1), False, False
            previous = 0
            for t, y in enumerate(ys):
                e = 'q' if t == 0 or previous == 0 else 'r'
                m = PI[truth] / b[truth]
                expectation = sum((kernel(e, yy, truth) * PI[truth] / update(b,e,yy)[1][truth]
                                   for yy in (0,1)), F(0))
                assert expectation == m
                martingale_checks += 1
                path_prob *= kernel(e,y,truth)
                _, b = update(b,e,y)
                excluded |= b[truth] <= alpha * PI[truth]
                # A smallest-cardinality posterior credible set with fixed ties.
                ranked = sorted(H, key=lambda h: (-b[h], h))
                cmask, total = 0, F(0)
                for h in ranked:
                    cmask |= 1 << h
                    total += b[h]
                    if total >= 1-alpha:
                        break
                naive_excluded |= not (cmask >> truth & 1)
                previous = y
            if excluded:
                failure += path_prob
            if naive_excluded:
                naive_failure += path_prob
        assert failure <= alpha
        cs_fail.append(failure)
        naive_fail.append(naive_failure)

    return {'contract': {'states':NAMES,'queries':Q,'noise':EPS,'prior':PI,
                         'sample_price':PRICE,'horizon':3,'risk_budget':budget},
            'topology_checks':topology_count,
            'hereditary_RF_kernel_checks':topology_count,
            'root_query_counts':{'RF_legal':sum(legal(bits,FULL) for bits in product((0,1),repeat=4)),
                                 'all_subsets_RF_legal':sum(all(bits[u] <= bits[v] for u,v in ORDER)
                                                          for bits in product((0,1),repeat=4))},
            'maximal_RF_carriers':{e:[names(m) for m in maximal_carriers(q)] for e,q in Q.items()},
            'deterministic_optimum':det,'randomized_optimum':random,
            'budget_frontier_table':frontier_table,
            'all_legal_carriers_comparison':'identical frontier to maximal-carrier reduction',
            'independent_exhaustive_trees':len(brute),
            'amplified_ideal_tree':amplification,
            'all_positive_prefix_gate_comparison':prefix_comparison,
            'simple_two_screen_policy': {'metrics':wm,'policy':pretty(witness)},
            'deterministic_frontier':[{'risk':r,'objective':v} for r,v,p in rows],
            'DP_stats':{**STATS,'cached_states':frontier.cache_info()._asdict()},
            'risk_recycling_counterexample':recycle,
            'Bayes_not_statewise_counterexample':prior_warning,
            'adaptive_CS_check':{'alpha':alpha,'depth':depth,'paths_per_state':2**depth,
                                 'statewise_ever_exclusion':cs_fail,
                                 'ordinary_credible_ever_exclusion':naive_fail,
                                 'one_step_martingale_equalities':martingale_checks}}


def encode(value):
    if isinstance(value,F):
        return {'exact':str(value),'decimal':float(value)}
    if isinstance(value,dict):
        return {k:encode(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):
        return [encode(v) for v in value]
    return value


if __name__ == '__main__':
    result = all_checks()
    output = Path(__file__).with_name('exact_results.json')
    output.write_text(json.dumps(encode(result),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(encode({k:result[k] for k in ('topology_checks','DP_stats',
           'deterministic_optimum','randomized_optimum','adaptive_CS_check')}),indent=2))
