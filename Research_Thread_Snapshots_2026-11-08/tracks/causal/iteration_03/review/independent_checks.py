"""Independent finite audit. No parent implementation imported; stdlib only."""
from functools import lru_cache
from itertools import permutations, combinations
from pathlib import Path
import json, time

ROOT = Path(__file__).resolve().parent
STATES = tuple((h >> 2 & 1, h >> 1 & 1, h & 1) for h in range(8))
ORDERS = tuple(permutations(range(3)))

def observations(f, g):
    table = []
    for mask in range(8):
        row = []
        for a,b,c in STATES:
            a = 0 if mask & 1 else a
            b = 0 if mask & 2 else b
            c = 0 if mask & 4 else c
            row.append(((f >> (2*a+b)) & 1, (g >> (2*b+c)) & 1))
        table.append(tuple(row))
    return tuple(table)

def partition(seq, support):
    groups = {}
    for h in support:
        groups.setdefault(seq[h], []).append(h)
    return tuple(tuple(g) for g in groups.values())

def partitions(n):
    def rec(values):
        if len(values) == n:
            yield tuple(values)
            return
        for j in range(max(values, default=-1)+2):
            yield from rec(values + [j])
    yield from rec([])

def solver(obs, support, labels):
    def homogeneous(group):
        return len({labels[h] for h in group}) <= 1
    @lru_cache(None)
    def solve(group, mask):
        for block in partition(obs[mask], group):
            if homogeneous(block):
                continue
            if not any(solve(block, mask | (1 << j))
                       for j in range(3) if not mask & (1 << j)):
                return False
        return True
    fixed = []
    for order in ORDERS:
        masks = [0]
        for j in order:
            masks.append(masks[-1] | (1 << j))
        sig = tuple(tuple(obs[m][h] for m in masks) for h in range(8))
        fixed.append(all(homogeneous(block) for block in partition(sig, support)))
    return solve(tuple(support), 0), tuple(fixed)

def policy(obs, support, labels):
    @lru_cache(None)
    def go(group, mask):
        out = []
        for block in partition(obs[mask], group):
            if len({labels[h] for h in block}) == 1:
                out.append({'origins': block, 'label': labels[block[0]], 'finish': True})
                continue
            for j in range(3):
                if mask & (1 << j):
                    continue
                child = go(block, mask | (1 << j))
                if child is not None:
                    out.append({'origins': block, 'reset': 'abc'[j], 'next': child})
                    break
            else:
                return None
        return out
    return go(tuple(support), 0)

def main():
    t0=time.perf_counter()
    # Series health: bit zero truth-table position 00 is 1, other positions 0.
    obs = observations(1,1)
    count = 0
    for size in range(1,9):
        for support in combinations(range(8),size):
            for lab in partitions(size):
                labels = dict(zip(support,lab))
                adaptive,fixed=solver(obs,support,labels)
                assert adaptive == any(fixed), (support,lab)
                # Independently check the stated deletion-of-one-coordinate criterion.
                hard = tuple(h for h in support if obs[0][h] == (0,0))
                criterion = not hard or any(
                    all(len({labels[h] for h in group}) == 1
                        for group in partition(tuple(tuple(x for k,x in enumerate(STATES[h]) if k != j) for h in range(8)),hard))
                    for j in range(3))
                assert adaptive == criterion, (support,lab)
                count += 1
    result={'series_health_support_label_partition_cases':count,
            'series_health_assertions':2*count}
    # Relaxation: all 256 local Boolean port pairs, binary origin labels,
    # support sizes ascending. Stop at first separation.
    tested=0
    witness=None
    for size in range(2,9):
        for support in combinations(range(8),size):
            for f in range(16):
                for g in range(16):
                    ob=observations(f,g)
                    for code in range(1,1 << (size-1)):
                        lab=(0,)+tuple(code >> k & 1 for k in range(size-1))
                        labels=dict(zip(support,lab))
                        a, fixed=solver(ob,support,labels)
                        tested += 1
                        if a and not any(fixed):
                            witness={'f':f,'g':g,'support':support,'labels':lab,
                                     'initial_outputs':[ob[0][h] for h in support],
                                     'policy':policy(ob,support,labels)}
                            break
                    if witness: break
                if witness: break
            if witness: break
        if witness: break
    result.update({'boolean_binary_search_cases':tested,'witness':witness,
                   'seconds':time.perf_counter()-t0})
    (ROOT/'independent_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__ == '__main__':main()
