"""Compare actual regenerated exclusion sets to the exact nine-round lineage."""
from collections import Counter
from itertools import permutations
from pathlib import Path
import json
from hashlib import sha256
D=Path(__file__).resolve().parent
B=D.parent
pin=lambda p,h: sha256(p.read_bytes()).hexdigest()==h
def load(group,name):
    return json.loads((B/('recoverable-memory-s7-'+group)/name).read_bytes())
expected=D/'lineage-expected.json'
assert pin(expected,'1f38622df830616886e6b361dafca42cd6b9570385cc303cf64389587322d53d')
expected=json.loads(expected.read_bytes())
source=load('slices-d5f52074','profiles.json')
types=list(map(tuple,source['types']))
assert types==list(map(tuple,expected['type_order']))
def vec(d):return tuple(d.get(t,0) for t in types)
all_profiles={tuple(x['counts']) for x in source['vectors']}
remaining={tuple(x['counts']) for x in source['vectors'] if x['passes_slice']}
assert len(all_profiles)==888 and len(remaining)==87
steps=[{'stage':'global parity and capacity','count':len(all_profiles)},{'stage':'slice rank','removed':sorted(all_profiles-remaining),'remaining':len(remaining)}]
def remove(label,vs):
    assert vs<=remaining and vs
    remaining.difference_update(vs)
    steps.append({'stage':label,'removed':sorted(vs),'remaining':len(remaining)})
slices=load('slices-d5f52074','slice-results.json')
assert any(x['status']=='infeasible' for x in slices['tests'])
target=list(zip(map(tuple,slices['types']),slices['counts']))
remove('four exceptional, seven-point slice',{vec({tuple(t[i] for i in pp):n for t,n in target}) for pp in permutations(range(3))})
def zipped(row):return vec(dict(zip(map(tuple,row['types']),row['counts'])))
coupled=load('coupled-82a526b8','replay.json')['orientations']
assert len(coupled)==6 and all(x['accepted']==0 for x in coupled)
remove('421 row',{zipped(r) for r in coupled})
bal=((3,2,2),(2,3,2),(2,2,3))
zero=load('balanced-c588d3b4','certificate.json')
assert len(zero)==3 and all(r['forced_total']!=r['required_total'] for r in zero)
remove('zero 331 rows',{vec(dict(zip(bal,r['long_fiber_counts']))) for r in zero})
one=load('one331-c2b5dfef','replay.json')['results']
assert len(one)==9 and all(x['survive']==0 for x in one)
remove('one 331 row',{zipped(r) for r in one})
two=load('two331-cd39c91f','replay.json')['orientations']
assert len(two)==27 and all(x['passing']['3']==0 for x in two)
def two_zipped(row):
    d=Counter(map(tuple,row['exceptional']))
    d.update(dict(zip(bal,row['balanced'])))
    return vec(d)
remove('two 331 rows',{two_zipped(r) for r in two})
three=json.loads((D/'separators.json').read_bytes())
assert len(three['checks'])==11 and all(x['min_slack']>0 for x in three['checks'])
six=bal+((1,3,3),(3,1,3),(3,3,1))
covered={vec(dict(zip(six,x))) for x in three['covered']}
expected_union={v for v in all_profiles if sum(v[types.index(t)] for t in bal)==16 and sum(v[types.index(t)] for t in six[3:])==3}
assert remaining<=covered and covered==expected_union and len(remaining)==39 and len(covered)==57
final={'residual_39':sorted(remaining),'previously_excluded_18':sorted(covered-remaining)}
remove('round nine separators',remaining.copy())
assert not remaining
final['stages']=steps
for k,v in final.items():
    assert json.loads(json.dumps(v))==expected[k],k
print('Full exclusion sequence reproduced: 888 → 87 → 84 → 78 → 75 → 66 → 39 → 0. Exact vector sets match.',flush=True)
