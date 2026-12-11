"""Verify exact coverage, historical overlaps, stronger-check identities and inherited receipts."""
from pathlib import Path
import hashlib,json,itertools
d=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text())
def rows(p):return list(map(json.loads,p.read_text().splitlines()))
orbit=load(d/'orbit-counts.json')
alternate=[r for p in sorted((d/'alternate').glob('*.jsonl')) for r in rows(p)]
assert len(alternate)==len(orbit)==150
a={r['geom']:r for r in alternate}
assert {g:r['classes'] for g,r in a.items()}==orbit and sum(orbit.values())==567454
base=[r for p in sorted((d/'batches').glob('native-*.jsonl')) for r in rows(p)]
assert len(base)==len({r['geom'] for r in base})==140
for r in base:
    peer=a[r['geom']]
    assert all(peer[k]==r[k] for k in ('classes','pass_count','extendedStar'))
assert all(r['pass_count']==0 for r in a.values() if len(set(r['geom'].split(',')))==3)
five=[g for g in orbit if len(set(g.split(',')))==5]
strong=load(d/'strong-receipts.json')
new={}
for x in strong:
    arow=a[x['geom']]
    assert len(x['receipts'])==arow['pass_count']
    assert set(arow['weak_indices'])=={r['i'] for r in x['receipts']}
    assert len({r['v'] for r in x['receipts']})==len(x['receipts'])
    assert all(r['leaves']==0 and r['cap'] is False and r['witness'] is None for r in x['receipts'])
    new[x['geom']]=len(x['receipts'])
assert set(new)=={five[i] for i in (23,47,61,63,65,79)} and sum(new.values())==111
exc=load(d/'historical-exceptions.json')
assert exc==load(d/'source'/'exceptions-result.json')
old={e['g'] for e in exc}
assert {g:r['pass_count'] for g,r in a.items() if g in old}=={'012,012,034,135,236':21,'012,013,014,025,026':74}
positive={g for g,r in a.items() if r['pass_count']}
assert positive==old|set(new)|{five[0]}
assert a[five[0]]['pass_count']==5 and a[five[0]]['extendedStar']==0
assert sum(r['pass_count'] for r in a.values())==211
subtotals={str(k):sum(n for g,n in orbit.items() if len(set(g.split(',')))==k) for k in (3,4,5)}
print('PASS balanced 567454 classes, 211 weak survivors, 0 final survivors')
