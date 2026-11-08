"""Exact finite static sensor selection. Standard library, no external solver.

This is an executable specification of known weighted covering ideas, not a
scalable new optimizer. Every selected sensor is from the fixed input library.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product, combinations
from pathlib import Path
import json
import random


@dataclass(frozen=True)
class Instance:
    alpha: tuple
    target: tuple
    sensors: tuple  # sensors[j][state]
    costs: tuple

    def __post_init__(self):
        assert len(self.alpha) == len(self.target)
        assert len(self.sensors) == len(self.costs)
        assert all(len(s) == len(self.target) for s in self.sensors)
        assert all(c >= 0 for c in self.costs)

    def selected(self, mask):
        return [j for j in range(len(self.sensors)) if mask & (1 << j)]

    def price(self, mask):
        return sum((self.costs[j] for j in self.selected(mask)), Q(0))

    def signature(self, state, mask):
        return (self.alpha[state],) + tuple(self.sensors[j][state] for j in self.selected(mask))


def conflict_rows(inst):
    rows = []
    for a, b in combinations(range(len(inst.target)), 2):
        if inst.alpha[a] == inst.alpha[b] and inst.target[a] != inst.target[b]:
            sensors = sum(1 << j for j, s in enumerate(inst.sensors) if s[a] != s[b])
            rows.append(((a,b), sensors))  # Empty clauses are retained as infeasibility.
    return rows


def direct_readout(inst, selected):
    """Independent grouping oracle, not implemented with conflict clauses."""
    readout = {}
    witnesses = {}
    for state, output in enumerate(inst.target):
        key = inst.signature(state, selected)
        if key in readout and readout[key] != output:
            return None, (witnesses[key], state)
        readout[key] = output
        witnesses[key] = state
    return readout, None


def solve_master(inst, clauses):
    feasible = [s for s in range(1 << len(inst.sensors)) if all(s & c for c in clauses)]
    if not feasible:
        return None
    # Cardinality tie-break removes optional zero-cost redundant sensors.
    return min(feasible, key=lambda s:(inst.price(s),s.bit_count(),s))


def solve_lazy(inst):
    clauses = []
    history = []
    while True:
        chosen = solve_master(inst, clauses)
        if chosen is None:
            return None, history
        _, pair = direct_readout(inst, chosen)
        if pair is None:
            history.append({'selected':inst.selected(chosen), 'cost':str(inst.price(chosen)),
                            'status':'globally_valid_and_optimal'})
            return chosen, history
        a,b = pair
        clause = sum(1 << j for j,s in enumerate(inst.sensors) if s[a] != s[b])
        assert clause not in clauses and not clause & chosen
        history.append({'selected':inst.selected(chosen),'cost':str(inst.price(chosen)),
                        'conflict':pair,'must_select_one_of':inst.selected(clause)})
        clauses.append(clause)
        if clause == 0:
            history.append({'status':'infeasible','witness':pair})
            return None, history


def solve_reference(inst):
    feasible = [s for s in range(1 << len(inst.sensors)) if direct_readout(inst,s)[1] is None]
    if not feasible:
        return None
    return min(feasible, key=lambda s:(inst.price(s),s.bit_count(),s))


def check_instance(inst):
    rows = conflict_rows(inst)
    clauses = [c for _,c in rows]
    for selected in range(1 << len(inst.sensors)):
        assert all(selected & c for c in clauses) == (direct_readout(inst,selected)[1] is None)
    direct = solve_reference(inst)
    master = solve_master(inst,clauses)
    lazy, history = solve_lazy(inst)
    assert direct == master == lazy
    assert (direct is not None) == all(c != 0 for c in clauses)
    if direct is not None:
        # Rigidly verify the synthesized table on EVERY feasible state.
        readout, _ = direct_readout(inst,direct)
        assert all(readout[inst.signature(x,direct)] == f for x,f in enumerate(inst.target))
    return direct, history


def partition(inst, mask):
    blocks = {}
    for x in range(len(inst.target)):
        blocks.setdefault(inst.signature(x,mask), []).append(x)
    return tuple(sorted(tuple(b) for b in blocks.values()))


def refines(p, q):
    return all(any(set(block) <= set(other) for other in q) for block in p)


def describe(inst):
    best, history = check_instance(inst)
    return {'alpha':inst.alpha,'target':inst.target,'sensors':inst.sensors,
            'costs':[str(c) for c in inst.costs],
            'conflict_constraints':[{'pair':pair,'sensor_indices':inst.selected(c)}
                                    for pair,c in conflict_rows(inst)],
            'selected':None if best is None else inst.selected(best),
            'minimum_cost':None if best is None else str(inst.price(best)),
            'partition':None if best is None else partition(inst,best),
            'lazy_trace':history}


def cover_instance(universe_size, sets, costs):
    return Instance((0,)*(universe_size+1), (0,)+(1,)*universe_size,
                    tuple((0,)+tuple(int(i in s) for i in range(universe_size)) for s in sets),
                    tuple(Q(c) for c in costs))


def examples():
    # No query sensor is supplied: XOR must be computed from the two actual bits.
    xor = Instance((0,)*4,(0,1,1,0),((0,0,1,1),(0,1,0,1)),(Q(2),Q(3)))
    impossible = Instance((0,)*4,(0,0,1,1),((0,1,0,1),),(Q(1),))
    # Reviewer's counterexample to a coarsest realizable sufficient partition.
    no_coarsest = Instance((0,)*4,(0,0,1,1),
                          ((0,1,0,0),(0,1,1,1),(0,0,0,1),(1,1,0,1)),(Q(1),)*4)
    enough = [s for s in range(16) if direct_readout(no_coarsest,s)[1] is None]
    ps = {partition(no_coarsest,s) for s in enough}
    coarsest = [q for q in ps if all(refines(p,q) for p in ps)]
    assert not coarsest
    p1,p2 = partition(no_coarsest,3),partition(no_coarsest,12)
    assert p1 == ((0,),(1,),(2,3)) and p2 == ((0,1),(2,),(3,))
    assert not refines(p1,p2) and not refines(p2,p1)
    # Strictly positive baseline: boundary p versus unnecessarily exposing guard g.
    sensors = ((0,0,1,1),(0,1,0,1))
    boundary = Instance((0,)*4,sensors[0],sensors,(Q(1),Q(100)))
    exposed = Instance((0,)*4,tuple(zip(*sensors)),sensors,(Q(1),Q(100)))
    relabelled = Instance((0,)*4,tuple(1-x for x in boundary.target),sensors,boundary.costs)
    assert conflict_rows(boundary) == conflict_rows(relabelled)
    constant = Instance((0,)*4,(0,)*4,sensors,boundary.costs)
    state_dependent = Instance((0,)*4,sensors[1],sensors,boundary.costs)
    # Conditional polarity at an EXPOSED output may change the actual requirement.
    assert constant.price(solve_reference(constant)) == 0
    assert state_dependent.price(solve_reference(state_dependent)) == 100
    # Canonical greedy failure, embedded in sensor selection by the reduction.
    greedy_case = cover_instance(6,({0,1,2,3},{0,1,4},{2,3,5}),(1,1,1))
    uncovered = {pair for pair,_ in conflict_rows(greedy_case)}
    selected = 0
    while uncovered:
        choices = []
        for j,s in enumerate(greedy_case.sensors):
            new = {pair for pair in uncovered if s[pair[0]] != s[pair[1]]}
            if new:
                choices.append((Q(len(new))/greedy_case.costs[j],-j,new))
        _,negj,new = max(choices,key=lambda v:(v[0],v[1]))
        selected |= 1 << -negj
        uncovered -= new
    assert greedy_case.price(selected) == 3
    assert greedy_case.price(solve_reference(greedy_case)) == 2
    out = {name:describe(inst) for name,inst in (
        ('jointly_needed_sensors',xor),('unavailable_information',impossible),
        ('no_coarsest_realizable_partition',no_coarsest),('boundary_contract',boundary),
        ('exposed_intermediate_contract',exposed),('greedy_is_not_exact',greedy_case))}
    out['no_coarsest_realizable_partition']['incomparable_sufficient_partitions'] = [p1,p2]
    out['no_coarsest_realizable_partition']['coarsest_sufficient_library_partition_exists'] = False
    out['greedy_is_not_exact']['greedy_cost'] = str(greedy_case.price(selected))
    out['state_dependent_boundary_change'] = {'constant_output_cost':0,'output_xor_hidden_guard_cost':100}
    return out


def validation():
    vectors = list(product((0,1),repeat=3))
    count = 0
    for s0,s1,f,alpha,costs in product(vectors,vectors,vectors,((0,0,0),(0,1,0)),product((0,1,3),repeat=2)):
        check_instance(Instance(alpha,f,(s0,s1),tuple(Q(c) for c in costs)))
        count += 1
    assert count == 9216
    rng = random.Random(20261104)
    sampled = 400
    for _ in range(sampled):
        n,m = rng.randrange(1,8),rng.randrange(0,7)
        inst = Instance(tuple(rng.randrange(3) for _ in range(n)),
                        tuple(rng.randrange(3) for _ in range(n)),
                        tuple(tuple(rng.randrange(2) for _ in range(n)) for _ in range(m)),
                        tuple(Q(rng.randrange(0,10),rng.randrange(1,4)) for _ in range(m)))
        check_instance(inst)
    reductions = 0
    subsets = [{i for i in range(3) if mask & (1<<i)} for mask in range(8)]
    for sets in product(subsets,repeat=3):
        inst = cover_instance(3,sets,(1,2,3))
        check_instance(inst)
        for mask in range(8):
            covered = set().union(*(sets[j] for j in range(3) if mask & (1<<j)))
            assert (covered == set(range(3))) == (direct_readout(inst,mask)[1] is None)
            reductions += 1
    return {'exhaustive_three_state_instances':count,
            'sampled_multiclass_rational_cost_instances':sampled,
            'set_cover_reduction_families':512,'set_cover_subset_equivalences':reductions,
            'algorithms_compared':'direct grouping, complete covering master, lazy pair clauses',
            'empty_libraries_zero_costs_and_unrecoverable_targets':'included'}


def main():
    result = {'status':'PASS','validation':validation(),'examples':examples(),
              'scope':'Static deterministic sensors, finite explicit feasible-state tables; no paid acquisition.',
              'novelty':'Known cover/reduct formulation and elementary consequences; no new theorem claimed.'}
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'validation':result['validation'],
                      'example_optima':{k:v.get('minimum_cost') for k,v in result['examples'].items()}},indent=2))


if __name__ == '__main__':
    main()
