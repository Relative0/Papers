from itertools import permutations
from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
p=d/'control-21.json'
rows=json.loads(p.read_text())['control_rows']
assert len(rows)==len(set(map(tuple,rows)))==21
t=list(permutations(range(7),3))
def covers(target,row):return all(row[x]==i for i,x in enumerate(target))
counts=[sum(covers(e,r) for r in rows) for e in t]
assert min(counts)>=1
histories=0
for perm in permutations(range(7)):
    row=next(r for r in rows if covers(perm[:3],r))
    for i in range(3):
        assert row[perm[i]]==i
        histories+=1
assert histories==15120
print('Verified 21 distinct rows, 210 ordered targets,',histories,'histories. Source SHA-256',hashlib.sha256(p.read_bytes()).hexdigest())
