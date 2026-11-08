"""Independent exhaustive review; standard library only, no parent checker import."""
import itertools
import json
from functools import lru_cache
from pathlib import Path

worlds = list(itertools.product(range(2), repeat=3))
target = lambda w: w[1] if w[0] == 0 else w[2]
ports = {'A': lambda w: w[0], 'B': lambda w: w[1],
         'C': lambda w: w[2], 'D': lambda w: 0}
all_ids = tuple(range(8))

def identify(ids):
    return len({target(worlds[i]) for i in ids}) <= 1

def fixed_identifies(names):
    cells = {}
    for i, w in enumerate(worlds):
        cells.setdefault(tuple(ports[q](w) for q in names), []).append(i)
    return all(identify(v) for v in cells.values())

@lru_cache(None)
def depth(ids):
    if identify(ids):
        return 0
    candidates = []
    for name, port in ports.items():
        cells = tuple(tuple(i for i in ids if port(worlds[i]) == a) for a in (0, 1))
        cells = tuple(c for c in cells if c)
        if len(cells) > 1:
            candidates.append(1 + max(depth(c) for c in cells))
    return min(candidates, default=float('inf'))

sets = [p for n in range(5) for p in itertools.combinations(ports, n)]
good = [p for p in sets if fixed_identifies(p)]
cross = [(i, j) for i in all_ids for j in all_ids if i < j and target(worlds[i]) != target(worlds[j])]
for names in sets:
    covered = all(any(ports[q](worlds[i]) != ports[q](worlds[j]) for q in names) for i, j in cross)
    assert covered == fixed_identifies(names)
assert len(cross) == 16
assert good == [('A', 'B', 'C'), ('A', 'B', 'C', 'D')]
assert depth(all_ids) == 2
root_depths = {}
for name, port in ports.items():
    cells = tuple(tuple(i for i in all_ids if port(worlds[i]) == a) for a in (0, 1))
    root_depths[name] = 1 + max(depth(c) for c in cells if c)
assert root_depths == {'A': 2, 'B': 3, 'C': 3, 'D': 3}

trajectories = []
for a, u, v in worlds:
    base = [(0,0),(0,0),(0,1),(1,1),(1,1)] if a == 0 else [(1,1),(1,1),(0,1),(0,0),(0,0)]
    path = [tuple(s) + (u,v) for s in base]
    path.append(path[-1][:2] + (0,v))
    path.append(path[-1][:2] + (0,0))
    path.append((0,) + path[-1][1:])
    path.append((0,0,0,0))
    assert all(sum(x != y for x, y in zip(s,t)) <= 1 for s,t in zip(path,path[1:]))
    offsets = (1,-1) if a == 0 else (-1,1)
    p_time, q_time = (2-offsets[0], 2-offsets[1])
    assert path[p_time][:2] == (0,0) and path[q_time][:2] == (1,1)
    assert all(0 <= 3 - t <= 2 for t in (p_time,q_time))
    assert ((p_time < q_time) == (a == 0))
    assert (path[0][2] if p_time < q_time else path[0][3]) == target((a,u,v))
    trajectories.append({'world':[a,u,v], 'path':path, 'offsets':offsets, 'f':target((a,u,v))})

result = {
    'world_count': len(worlds), 'cross_label_pair_count':len(cross),
    'fixed_sets_checked':len(sets), 'identifying_fixed_sets':good,
    'minimum_fixed_queries':min(map(len,good)), 'minimum_adaptive_worst_queries':depth(all_ids),
    'best_depth_if_first_port':root_depths,
    'min_fixed_bits_rounds':[21,24], 'min_adaptive_bits_rounds':[14,16],
    'clock_plus_fresh_identifies':fixed_identifies(('A','D')),
    'clock_fresh_counterexample':[[0,0,0],[0,1,0]],
    'trajectories':trajectories,
    'scope':'Independent finite check of declared 8-history template, not broader history model.'
}
Path(__file__).with_name('independent_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k != 'trajectories'},indent=2))
