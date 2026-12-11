from itertools import product, combinations
from collections import Counter
from math import prod
from pathlib import Path
import json

sizes = sorted((s for s in product(range(1,6), repeat=3) if sum(s)==7),key=prod)
data=[]
# Derive O_i from actual projected cells for representative words.
for s in sizes:
    word=[i for i in range(3) for j in range(s[i])]
    trips=list(product(*(tuple(x for x,v in enumerate(word) if v==i) for i in range(3))))
    odd=[]
    for i in range(3):
        degrees=Counter(t[:i]+t[i+1:] for t in trips)
        odd.append(sum(v%2 for v in degrees.values()))
    assert odd==[prod(s)//a if a%2 else 0 for a in s]
    data.append((len(trips),odd))
shapes=[(1,1,5),(1,2,4),(1,3,3),(2,2,3)]
out=[]
def evaluate(counts):
    total=sum(n*t for n,(t,_) in zip(counts,data))
    odd=[sum(n*o[i] for n,(_,o) in zip(counts,data)) for i in range(3)]
    if any(total+v<252 for v in odd): return
    shape=[sum(n for n,s in zip(counts,sizes) if tuple(sorted(s))==k) for k in shapes]
    excess=total-210
    occ=[sum(n*s[i] for n,s in zip(counts,sizes)) for i in range(3)]
    out.append(dict(counts=counts,shape=shape,E=excess,odd=odd,occ=occ,
                    passes_slice=all(v+excess>=49 for v in occ)))
def generate(j,k,slack,counts):
    if j==len(sizes)-1:
        evaluate(counts+[k])
        return
    delta=12-data[j][0]
    for n in range(min(k,slack//delta if delta else k)+1):
        generate(j+1,k-n,slack-n*delta,counts+[n])
if __name__=='__main__':
    generate(0,19,18,[])
    old=Counter(tuple(d['shape']) for d in out)
    new=Counter(tuple(d['shape']) for d in out if d['passes_slice'])
    assert len(old)==10 and len(out)==888
    for shape in sorted(old): print(shape,old[shape],new[shape])
    print("old/new",len(out),sum(new.values()))
    Path(__file__).with_name('profiles.json').write_text(json.dumps(dict(types=sizes,vectors=out)))

