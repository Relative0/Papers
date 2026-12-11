"""Independent replay of the source screen, rank refinement and targeted seven-point obstruction."""
from collections import Counter
from itertools import combinations_with_replacement as cwr, permutations, product
from math import prod
from pathlib import Path
import json
root=Path(__file__).resolve().parent
packet=json.loads((root/'profiles.json').read_text())
target=json.loads((root/'slice-results.json').read_text())
order=[tuple(x) for x in packet['types']]
def compositions(n,k):
    if k==1:
        yield (n,)
    else:
        for j in range(n+1):
            for rest in compositions(n-j,k-1): yield (j,)+rest
groups=[sorted(set(permutations(s))) for s in [(5,1,1),(4,2,1),(3,3,1),(3,2,2)]]
old=set()
new=set()
for shape in compositions(19,4):
    T=sum(n*cap for n,cap in zip(shape,(5,8,9,12)))
    if T<210: continue
    for assign in product(*(compositions(n,len(g)) for n,g in zip(shape,groups))):
        d={s:n for g,v in zip(groups,assign) for s,n in zip(g,v) if n}
        if any(sum(n*(prod(s)//s[i]) for s,n in d.items() if s[i]%2)+T<252 for i in range(3)): continue
        v=tuple(d.get(s,0) for s in order)
        old.add(v)
        if all(sum(n*s[i] for s,n in d.items())+T-210>=49 for i in range(3)): new.add(v)
assert old=={tuple(v['counts']) for v in packet['vectors']}
assert new=={tuple(v['counts']) for v in packet['vectors'] if v['passes_slice']}
# Tight origin 2: total of (rectangle count + area) is exactly 7*37.
s=target['types']; counts=target['counts']
local=[]
for h in product(*(range(n+1) for n in counts)):
    area=sum(k*a*b for k,(a,b,c) in zip(h,s))
    if area<30 or sum(h)+area!=37: continue
    if any(area+sum(k*(a if b%2 else 0) for k,(a,b) in zip(h,rect))<36
           for rect in [[(t[0],t[1]) for t in s],[(t[1],t[0]) for t in s]]): continue
    local.append(tuple(h))
assert set(local)=={tuple(v) for v in target['tests'][0]['patterns']}
t=tuple(n*z[2] for n,z in zip(counts,s))
tried=0
for parts in cwr(local,7):
    tried+=1
    assert tuple(map(sum,zip(*parts)))!=t
# Verify the positive control by directly assigning a fixed origin in all 21 known rows.
seeds=['0001221','0110202','0021012']
rows=[w[i:]+w[:i] for w in seeds for i in range(7)]
assert all(any([r[a],r[b],r[c]]==list('012') for r in rows) for a,b,c in permutations(range(7),3))
for entry,n in [(target['positive'],[21]),(target['tests'][1],counts),(target['tests'][2],counts)]:
    ws=entry['witness']
    assert len(ws)==7 and list(map(sum,zip(*ws)))==entry['target'] and all(w in entry['patterns'] for w in ws)
assert target['negative']['status']=='infeasible' and 18*2+(18*12-210)<49
print('Verified',len(old),len(new),len(local),tried,'and controls.')

