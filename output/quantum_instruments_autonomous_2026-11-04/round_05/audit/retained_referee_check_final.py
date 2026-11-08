"""Fresh referee checks: exact bitmask-subcube census, no frontier pruning.

Writes only beside this file. The draft is read from frozen_v1.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
FROZEN = HERE.parent
FSET = {4,6,8,10,14,17,18,19,20,22,24,25,30,31}
HSET = {0,4,5,6,7,8,10,12,14,15,20,22,23,24,26,27,28,31}

def frontier(vectors):
    ps = set(vectors)
    return sorted(p for p in ps if not any(q != p and all(a <= b for a,b in zip(q,p)) for q in ps))

def solve(n, ones):
    @lru_cache(None)
    def census(mask, value):
        labels = {int(x in ones) for x in range(1 << n) if x & mask == value}
        out = Counter()
        if len(labels) == 1:
            y = next(iter(labels))
            out[(0,1-y,y)] = 1
        for i in range(n):
            bit = 1 << i
            if mask & bit:
                continue
            left = census(mask | bit, value)
            right = census(mask | bit, value | bit)
            for (d0,a0,b0),c0 in left.items():
                for (d1,a1,b1),c1 in right.items():
                    out[(1+max(d0,d1),a0+a1,b0+b1)] += c0*c1
        return out

    @lru_cache(None)
    def scalar(mask, value, budget):
        labels = {int(x in ones) for x in range(1 << n) if x & mask == value}
        if len(labels) == 1:
            y = next(iter(labels))
            return ((1-y,y),)
        if budget == 0:
            return ()
        ps = set()
        for i in range(n):
            bit = 1 << i
            if mask & bit:
                continue
            for a in scalar(mask|bit, value, budget-1):
                for b in scalar(mask|bit, value|bit, budget-1):
                    ps.add((a[0]+b[0], a[1]+b[1]))
        best = min(map(max,ps),default=None)
        return tuple(sorted(p for p in ps if max(p) == best))

    tally = census(0,0)
    return {'trees': sum(tally.values()), 'triples':len(tally),
            'budgets':[{'d':d, 'frontier':frontier((a,b) for h,a,b in tally if h<=d),
                        'trees':sum(c for (h,a,b),c in tally.items() if h<=d),
                        'scalar':scalar(0,0,d)} for d in range(n+1)]}

f = solve(5,FSET)
h = solve(5,HSET)
g = solve(4,{0,1,2,3,7,8})
assert f['trees'] == 1682360694 and f['triples'] == 98
assert f['budgets'][3]['frontier'] == []
assert f['budgets'][4]['frontier'] == [(8,7)]
assert f['budgets'][4]['trees'] == 18
assert f['budgets'][5]['frontier'] == [(7,7)]
assert h['trees'] == 3192201216 and h['triples'] == 87
assert h['budgets'][4]['frontier'] == []
assert h['budgets'][5]['frontier'] == [(7,9),(8,8)]
assert h['budgets'][5]['scalar'] == ((7,9),(8,9))
assert g['budgets'][4]['frontier'] == [(4,4),(5,3)]

draft = (FROZEN/'manuscript.txt').read_text(encoding='utf-8')
table_block = draft.split('x (decimal) | x4 x3 x2 x1 x0 | f(x)',1)[1].split('Budget 4; ordered query paths -> output:',1)[0]
table_rows = re.findall(r'^\s*(\d+)\s*\|\s*([01]{5})\s*\|\s*([01])\s*$',table_block,re.M)
assert len(table_rows) == 32
for x,bits,y in table_rows:
    assert int(x) == int(bits,2)
    assert int(y) == int(int(x) in FSET)
tree_results = {}
for budget in (4,5):
    block = draft.split(f'Budget {budget}; ordered query paths -> output:',1)[1].split('Paths retain',1)[0]
    leaves = []
    for line in block.splitlines():
        if '->' not in line:
            continue
        conditions = [(int(i),int(b)) for i,b in re.findall(r'x(\d)=(\d)',line)]
        assert len(set(i for i,b in conditions)) == len(conditions)
        leaves.append((conditions,int(line.split('->')[1])))
    for x in range(32):
        matches = [y for cs,y in leaves if all(((x>>i)&1)==b for i,b in cs)]
        assert matches == [int(x in FSET)], (budget,x,matches)
    # Verify the listed paths form a deterministic ordered tree, not just a partition.
    next_at_prefix = {}
    for cs,y in leaves:
        for k,(i,b) in enumerate(cs):
            prefix = tuple(cs[:k])
            assert prefix not in next_at_prefix or next_at_prefix[prefix] == i
            next_at_prefix[prefix] = i
    result = {'depth':max(len(cs) for cs,y in leaves),
              'profile':[sum(y==j for cs,y in leaves) for j in (0,1)],
              'assignments_checked':32}
    assert result['depth'] == budget
    assert result['profile'] == ([8,7] if budget==4 else [7,7])
    tree_results[str(budget)] = result

out = {'status':'PASS','f_star':f,'h':h,'g':g,'appendix_trees':tree_results,
       'appendix_truth_table_rows':len(table_rows),
       'scope':'Exact integer census and listed witness checks; no channel SDP, no novelty certification.',
       'input_sha256':hashlib.sha256((FROZEN/'manuscript.txt').read_bytes()).hexdigest()}
manifest = json.loads((HERE/'final_input_manifest.json').read_text(encoding='utf-8'))
for item in manifest:
    assert hashlib.sha256((FROZEN/item['path']).read_bytes()).hexdigest() == item['sha256'], item['path']
out['frozen_manifest_files_verified'] = len(manifest)
(HERE/'referee_check_results.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))
