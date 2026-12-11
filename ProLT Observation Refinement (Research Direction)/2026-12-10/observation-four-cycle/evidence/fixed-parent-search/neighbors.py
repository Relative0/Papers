"""On each selected endpoint try one split deletion, with zero or one order edit."""
from collections import Counter
from itertools import permutations,combinations
import json,time
from search import D,closure,euler_ok,test,canonical,replay

def variants(vs,r):
    yield ['none'],r
    for a,b in replay.covers(vs,r):
        yield ['remove',a,b],r-{(a,b)}
    for a,b in permutations(vs,2):
        if (a,b) in r or (b,a) in r:continue
        # A path uses the new directed comparison at most once.
        below=[v for v in vs if v==a or (v,a) in r]
        above=[v for v in vs if v==b or (b,v) in r]
        yield ['add',a,b],r|{(x,y) for x in below for y in above}

def scan(idx,raw,deadline):
    bits=raw['allowed_bits'];vertices=sorted(bits);order=closure(vertices,raw['covers'])
    counts=Counter();hits=[];core=['a','f0','f0_1_2','y']
    for v in vertices:
        if len(bits[v])!=2:continue
        vs=[x for x in vertices if x!=v]
        r={(x,y) for x,y in order if v not in (x,y)}
        for edit,new in variants(vs,r):
            assert time.monotonic()<deadline
            if not set(combinations(core,2))<=new:counts['core order']+=1;continue
            if not euler_ok(vs,new,bits):counts['Euler mismatch']+=1;continue
            model=dict(allowed_bits={x:bits[x] for x in vs},covers=replay.covers(vs,new))
            outcome=test(model);counts[outcome]+=1
            if outcome=='pass':hits.append(dict(parent=idx,removed=v,edit=edit,model=model))
    return dict(parent=idx,counts=counts,hits=hits)

if __name__=='__main__':
    graph=json.loads((D/'graph.json').read_text())
    n=min(len(x['model']['allowed_bits']) for x in graph['nodes'])
    ids=[i for i,x in enumerate(graph['nodes']) if len(x['model']['allowed_bits'])==n]
    # One complete level of edits on at most twelve nonisomorphic smallest models.
    deadline=time.monotonic()+300
    rows=[scan(i,graph['nodes'][i]['model'],deadline) for i in ids[:12]]
    (D/'neighbors.json').write_text(json.dumps(dict(states=n,available=ids,rows=rows),separators=(',',':'))+'\n')
    print('tested',len(rows),'smallest endpoints out of',len(ids),'passing operations',sum(len(r['hits']) for r in rows))
