"""Exact finite checks for temporal distributed self-models, iteration 1.

Python 3.10+, standard library only. Run from any directory:
  python -X utf8 checks.py
Writes only checks.json next to this script. No stochastic simulations.
"""
from collections import deque
from itertools import product
import json
from pathlib import Path


def solve_parity(n, edges):
    """BFS signed-graph solver; returns witness, component count, bad-cycle IDs."""
    adj = [[] for _ in range(n)]
    for i, (u, v, b) in enumerate(edges):
        adj[u].append((v, b, i))
        adj[v].append((u, b, i))
    value = [None] * n
    parent = [None] * n
    parent_edge = [None] * n
    components = 0
    for root in range(n):
        if value[root] is not None:
            continue
        components += 1
        value[root] = 0
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v, b, eid in adj[u]:
                if value[v] is None:
                    value[v] = value[u] ^ b
                    parent[v], parent_edge[v] = u, eid
                    queue.append(v)
                elif value[u] ^ value[v] != b:
                    # Paths to the lowest common ancestor, plus the bad edge.
                    ancestors = set()
                    a = u
                    while a is not None:
                        ancestors.add(a)
                        a = parent[a]
                    a = v
                    right = []
                    while a not in ancestors:
                        right.append(parent_edge[a])
                        a = parent[a]
                    lca = a
                    left = []
                    a = u
                    while a != lca:
                        left.append(parent_edge[a])
                        a = parent[a]
                    return None, None, left + right + [eid]
    return tuple(value), components, None


def brute_parity(n, edges):
    return [x for x in product(range(2), repeat=n)
            if all(x[u] ^ x[v] == b for u, v, b in edges)]


def forward(states, initial, observations, transitions):
    """Exact set-valued filter with stored predecessor for a witness."""
    frontier = set(initial) & set(observations[0])
    layers = [frontier]
    parents = []
    for obs, rel in zip(observations[1:], transitions):
        prev = {}
        for x, y in sorted(rel):
            if x in frontier and y in obs:
                prev.setdefault(y, x)
        frontier = set(prev)
        parents.append(prev)
        layers.append(frontier)
    if not frontier:
        return layers, None
    x = min(frontier)
    trajectory = [x]
    for prev in reversed(parents):
        x = prev[x]
        trajectory.append(x)
    return layers, list(reversed(trajectory))


def examples():
    states = list(product(range(2), repeat=3))
    flip_a = {(x, (x[0] ^ 1, x[1], x[2])) for x in states}
    stable = {(x, x) for x in states}
    obs0 = {x for x in states if x[0] ^ x[1] == 0 and x[1] ^ x[2] == 0}
    obs1 = {x for x in states if x[2] ^ x[0] == 1}
    layers, witness = forward(states, states, [obs0, obs1], [flip_a])
    assert len(layers[-1]) == 2 and witness in [[(0,0,0),(1,0,0)], [(1,1,1),(0,1,1)]]
    odd = {x for x in states if x[0] ^ x[1] == 0 and x[1] ^ x[2] == 0 and x[2] ^ x[0] == 1}
    assert not odd
    _, impossible_witness = forward(states, states, [obs0, obs1], [stable])
    assert obs0 and obs1 and impossible_witness is None
    # Spatial AB0=0, BC0=0, CA1=1; temporal A flips, B,C persist.
    edges = [(0,1,0), (1,2,0), (5,3,1), (0,3,1), (1,4,0), (2,5,0)]
    sols = brute_parity(6, edges)
    assert len(sols) == 2
    contradictory = edges[:3] + [(0,3,0), (1,4,0), (2,5,0)]
    x, _, cycle = solve_parity(6, contradictory)
    assert x is None and cycle
    xor = 0
    degree = [0]*6
    for eid in cycle:
        a,b,c = contradictory[eid]
        xor ^= c
        degree[a] += 1
        degree[b] += 1
    assert xor == 1 and all(d % 2 == 0 for d in degree)
    # Single-bit boundary marginals lose a two-bit correlation.
    boundary = {(0,0), (1,1)}
    unary_product = set(product({x[0] for x in boundary}, {x[1] for x in boundary}))
    assert (0,1) in unary_product and (0,1) not in boundary
    return {
        "stale_but_realizable": {"sample_times": [0,0,1], "arrivals": [2,2,2], "delay_bound": 2,
            "reports_AB_BC_CA": [0,0,1], "transition": "A flips once; B,C persist", "trajectory": [(0,0,0),(1,0,0)],
            "algorithm_returned_trajectory": witness,
            "trajectory_count": len(sols), "naive_same_time_assignment_count": len(odd)},
        "same_time_unsat": {"sample_times": [0,0,0], "reports_AB_BC_CA": [0,0,1], "assignments": 0},
        "cross_time_unsat": {"sample_times": [0,0,1], "transition": "all bits persist",
            "slice_counts": [len(obs0),len(obs1)], "trajectory_count": 0,
            "violated_cycle_edge_ids": cycle, "cycle_xor": xor},
        "boundary_correlation": {"exact_relation": sorted(boundary), "product_of_unary_projections": sorted(unary_product)}
    }


def exhaustive_graph_check():
    # Two spatial triangles plus three temporal edges. Each edge is absent/0/1.
    skeleton = [(0,1),(1,2),(2,0),(3,4),(4,5),(5,3),(0,3),(1,4),(2,5)]
    cases = sat = unsat = assignment_tests = 0
    for labels in product((-1,0,1), repeat=len(skeleton)):
        edges = [(u,v,b) for (u,v),b in zip(skeleton,labels) if b != -1]
        truth = brute_parity(6, edges)
        assignment_tests += 64
        witness, c, cycle = solve_parity(6, edges)
        assert bool(truth) == (witness is not None)
        if truth:
            sat += 1
            assert witness in truth and len(truth) == 2**c
        else:
            unsat += 1
            parity, degree = 0, [0]*6
            for eid in cycle:
                u,v,b = edges[eid]
                parity ^= b
                degree[u] += 1
                degree[v] += 1
            assert parity == 1 and all(d % 2 == 0 for d in degree)
        cases += 1
    return {"cases": cases, "sat": sat, "unsat": unsat, "brute_assignment_tests": assignment_tests,
            "scope": "all 3^9 absent/0/1 edge labelings of a six-vertex two-slice skeleton; witness/count/cycle checked"}


def exhaustive_dp_check():
    states = [0,1]
    subsets = [{x for x,b in zip(states, mask) if b} for mask in product(range(2), repeat=2)]
    pairs = list(product(states, repeat=2))
    relations = [{p for p,b in zip(pairs, mask) if b} for mask in product(range(2), repeat=4)]
    cases = 0
    for obs in product(subsets, repeat=3):
        for rel in product(relations, repeat=2):
            layers, witness = forward(states, states, obs, rel)
            truth = [x for x in product(states, repeat=3)
                     if all(x[t] in obs[t] for t in range(3))
                     and all((x[t],x[t+1]) in rel[t] for t in range(2))]
            assert (witness is not None) == bool(truth)
            assert layers[-1] == {x[-1] for x in truth}
            if witness is not None:
                assert tuple(witness) in truth
            cases += 1
    return {"cases": cases, "scope": "all observation sets and all transitions on 2 states over 3 time slices"}


def chain_messages(relations):
    """Three pair-relation bags (x0,x1)-(x1,x2)-(x2,x3)."""
    r0,r1,r2 = relations
    m21 = {b for b,c in r2}
    m10 = {a for a,b in r1 if b in m21}
    candidates = [(a,b) for a,b in r0 if b in m10]
    if not candidates:
        return None, [sorted(m21),sorted(m10)]
    a,b = min(candidates)
    c = min(c for bb,c in r1 if bb==b and c in m21)
    d = min(d for cc,d in r2 if cc==c)
    return (a,b,c,d), [sorted(m21),sorted(m10)]


def exhaustive_tree_check():
    pairs = list(product(range(2), repeat=2))
    relations = [{p for p,b in zip(pairs,mask) if b} for mask in product(range(2),repeat=4)]
    cases = 0
    for rr in product(relations, repeat=3):
        witness,_ = chain_messages(rr)
        truth = [x for x in product(range(2),repeat=4) if all((x[i],x[i+1]) in rr[i] for i in range(3))]
        assert (witness is not None) == bool(truth)
        if witness is not None:
            assert witness in truth
        cases += 1
    return {"cases":cases, "scope":"all 16^3 binary pair-relation triples on a join-tree chain"}


def raw_pipeline(bits):
    n = len(bits)
    queues = [deque([bits[i]]) if i else deque() for i in range(n)]
    received = []
    rounds = hops = 0
    while len(received) < n-1:
        arrivals = []
        for i in range(1,n):
            if queues[i]:
                arrivals.append((i-1,queues[i].popleft()))
                hops += 1
        assert arrivals
        for target,b in arrivals:
            if target == 0:
                received.append(b)
            else:
                queues[target].append(b)
        rounds += 1
    parity = bits[0]
    for b in received:
        parity ^= b
    return parity,rounds,hops


def aggregate_pipeline(bits):
    n = len(bits)
    accum = list(bits)
    ready = {n-1}
    rounds = hops = 0
    while 0 not in ready:
        arrivals = []
        for i in sorted(ready):
            if i:
                arrivals.append((i-1,accum[i]))
        assert arrivals
        ready = set()
        for target,b in arrivals:
            accum[target] ^= b
            ready.add(target)
            hops += 1
        rounds += 1
    return accum[0],rounds,hops


def protocol_check():
    rows, cases = [],0
    g = 8
    for n in range(2,9):
        for bits in product(range(2),repeat=n):
            a,ra,ha = raw_pipeline(bits)
            b,rb,hb = aggregate_pipeline(bits)
            assert a == b == sum(bits) % 2
            assert ra == rb == n-1
            assert ha == n*(n-1)//2 and hb == n-1
            cases += 1
        rows.append({"nodes":n,"root_rounds_both":n-1,
                     "raw_bit_hops_payload":ha,"aggregate_bit_hops_payload":hb,
                     "raw_bit_hops_with_8bit_epoch":(g+1)*ha,
                     "aggregate_bit_hops_with_8bit_epoch":(g+1)*hb})
    # Two possible unseen final report completions agree before its deadline.
    prefix = [0,0]
    assert sum(prefix+[0]) % 2 == 0 and sum(prefix+[1]) % 2 == 1
    return {"cases":cases,"rows":rows,"packet_bits":9,"capacity":"one 9-bit packet per directed edge per round",
            "output_contract":"one exact parity decision at root; no witness/broadcast requested",
            "same_star_topology":"raw and aggregate both n-1 packets and 1 round"}


if __name__ == "__main__":
    result = {"method":"exact enumeration and assertions; standard library; CPU only",
              "examples":examples(), "graph":exhaustive_graph_check(), "dynamic_program":exhaustive_dp_check(),
              "join_tree":exhaustive_tree_check(), "communication":protocol_check()}
    destination = Path(__file__).resolve().with_name("checks.json")
    destination.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({k:{kk:vv for kk,vv in v.items() if kk in {"cases","sat","unsat","brute_assignment_tests"}}
                      for k,v in result.items() if isinstance(v,dict) and "cases" in v},indent=2))
    print("All exact checks passed. Output: " + str(destination))
