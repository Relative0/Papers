"""Pointwise tests and Hall obstructions for two distinguishable exceptional rows."""
from pathlib import Path
import json
from itertools import product,combinations
from hashlib import sha256

D=Path(__file__).resolve().parent
PRIOR=D.parent/'recoverable-memory-s7-one331-c2b5dfef'/'receipt.json'
DATA=D.parent/'recoverable-memory-s7-slices-d5f52074'/'profiles.json'
BAL=[(3,2,2),(2,3,2),(2,2,3)]
def inputs():
    assert sha256(DATA.read_bytes()).hexdigest()=='6d047cf1c5a09ca828db763595ece819ccd0a6db7727537866fb901b6ceaa6f2'
    assert sha256(PRIOR.with_name('replay.json').read_bytes()).hexdigest()=='9b3a68bc47ab20966bef28b225c04806361f69ead7c342e81982c767bd52fe86'
    data=json.loads(DATA.read_bytes())
    result=[]
    for v in data['vectors']:
        if v['shape']!=[0,0,2,17] or not v['passes_slice']: continue
        freq={tuple(t):n for t,n in zip(data['types'],v['counts']) if n}
        exc=sorted(t for t,n in freq.items() if min(t)==1 for _ in range(n))
        result.append((exc,[freq.get(t,0) for t in BAL]))
    assert len(result)==27
    return result

def local(exc,counts,rank=True):
    ts=exc+BAL
    ns=(1,1,*counts)
    checks=(30,37,36,36) if rank else (36,36)
    lookup={}
    for i in range(3):
        j,k=[l for l in range(3) if l!=i]
        weights=[(t[j]*t[k],1+t[j]*t[k],t[j]*(t[k]+t[k]%2),t[k]*(t[j]+t[j]%2)) for t in ts]
        if not rank: weights=[w[2:] for w in weights]
        hi=[sum(t[i]*n*w[z] for t,n,w in zip(ts,ns,weights))-6*floor for z,floor in enumerate(checks)]
        for a,b in product((0,1),repeat=2):
            keep=set()
            for h in product(*(range(n+1) for n in counts)):
                if all(lo<=sum(n*w[z] for n,w in zip((a,b,*h),weights))<=hi[z]
                       for z,lo in enumerate(checks)):
                    keep.add(h)
            lookup[i,a,b]=keep
    options={}
    for a,b in product(range(3),repeat=2):
        sets=[lookup[i,int(a==i),int(b==i)] for i in range(3)]
        rows=[]
        for u,v in product(sets[0],sets[1]):
            w=tuple(n-x-y for n,x,y in zip(counts,u,v))
            if w in sets[2]: rows.append((u,v,w))
        if rows: options[a,b]=sorted(rows)
    return options

def hall(exc,options):
    for k in range(1,4):
        for subset in combinations(range(3),k):
            neighbors=sorted(set(b for a,b in options if a in subset))
            need=sum(exc[0][a] for a in subset)
            have=sum(exc[1][b] for b in neighbors)
            if need>have: return dict(subset=subset,neighbors=neighbors,need=need,have=have)
    return None

def main():
    results=[]
    for exc,counts in inputs():
        row=dict(exceptional=exc,balanced=counts)
        for key,flag in [('parity',False),('full',True)]:
            opts=local(exc,counts,flag)
            row[key]=dict(support=sorted(opts),hall=hall(exc,opts),
                          patterns=sum(map(len,opts.values())))
        results.append(row)
    (D/'screen.json').write_text(json.dumps(results,indent=2)+'\n')
    for key in ('parity','full'):
        print(key,'empty',sum(not r[key]['support'] for r in results),
              'excluded',sum(bool(r[key]['hall']) for r in results))
    for r in results:
        if not r['full']['hall']: print('survives',r['exceptional'],r['balanced'],r['full'])
if __name__=='__main__': main()

