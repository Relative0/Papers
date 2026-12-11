"""Independent finite replay: derive slice coefficients from pairs, enumerate splits by row type."""
from pathlib import Path
from itertools import product, permutations
from collections import Counter
from hashlib import sha256
import json, time
D=Path(__file__).resolve().parent
prior=D.parent/'recoverable-memory-s7-slices-d5f52074'/'profiles.json'
known=D.parent/'recoverable-memory-s7-c360b3cc'/'verified.json'

def weights(shape,i):
    # Fix one image of origin i. Count actual allowed ordered pairs,
    # measuring both directional odd-degree counts from these pairs.
    w=[q for q in range(3) for _ in range(shape[q])]
    x=w.index(i)
    j,k=[q for q in range(3) if q!=i]
    pairs=[(a,b) for a,b in permutations([y for y in range(7) if y!=x],2)
           if w[a]==j and w[b]==k]
    A=len(pairs)
    return (A,A+1,*(A+sum(v%2 for v in Counter(p[t] for p in pairs).values()) for t in (0,1)))

def local_allowed(types,counts,i):
    coeff=[weights(t,i) for t in types]
    target=[c*t[i] for c,t in zip(counts,types)]
    result=set()
    for h in product(*(range(c+1) for c in counts)):
        # Check both the point and the aggregate of the six remaining points.
        for j,m in enumerate((30,37,36,36)):
            score=sum(k*w[j] for k,w in zip(h,coeff))
            rest=sum((t-k)*w[j] for t,k,w in zip(target,h,coeff))
            if score<m or rest<6*m: break
        else: result.add(h)
    return result

def explicit_replay(types,counts):
    role=[local_allowed(types,counts,i) for i in range(3)]
    # Each option independently splits a type's physical-row multiplicity among all origins.
    parts=[[(a,b,n-a-b) for a in range(n+1) for b in range(n-a+1)] for n in counts]
    examined=accepted=0
    for packet in product(*parts):
        examined+=1
        if all(h in allowed for h,allowed in zip(zip(*packet),role)):
            accepted+=1
    return dict(types=types,counts=counts,role_patterns=[sorted(s) for s in role],
                examined=examined,accepted=accepted)

def main():
    raw=prior.read_bytes()
    assert sha256(raw).hexdigest()=='6d047cf1c5a09ca828db763595ece819ccd0a6db7727537866fb901b6ceaa6f2'
    p=json.loads(raw); start=time.monotonic()
    results=[]
    for v in p['vectors']:
        if v['passes_slice'] and v['shape']==[0,1,2,16]:
            ts,ns=zip(*[(t,n) for t,n in zip(p['types'],v['counts']) if n])
            r=explicit_replay(ts,ns)
            assert r['examined']==204120 and r['accepted']==0
            results.append(r)
    assert len(results)==6
    # Positive control from the earlier code, verified directly on every triple.
    raw=known.read_bytes()
    assert sha256(raw).hexdigest()=='557eee6085428151cef46d62fc33cf942199ef42fd0673c9e714265ccfccc077'
    rows=[tuple(map(int,r)) for r in json.loads(raw)['rows']]
    triples=list(permutations(range(7),3))
    def missing(code):
        return [t for t in triples if not any(tuple(w[y] for y in t)==(0,1,2) for w in code)]
    assert not missing(rows)
    types=sorted(set(tuple(w.count(i) for i in range(3)) for w in rows))
    counts=[sum(tuple(w.count(i) for i in range(3))==s for w in rows) for s in types]
    sets=[local_allowed(types,counts,i) for i in range(3)]
    for x in range(7):
        vec=[tuple(sum(w[x]==i and tuple(w.count(j) for j in range(3))==s for w in rows)
                   for s in types) for i in range(3)]
        assert all(h in allowed for h,allowed in zip(vec,sets))
        assert list(map(sum,zip(*vec)))==counts
    # Negative control: the 18-row 322 profile violates the role slice bound.
    assert not local_allowed([(3,2,2)],[18],1)
    print('orientations:',len(results),'coupled splits:',sum(r['examined'] for r in results),
          'accepted:',sum(r['accepted'] for r in results),'seconds',round(time.monotonic()-start,3))
    evidence=dict(orientations=results,positive_points=7,positive_triples=len(triples),
                  negative_18_row_control='rejected')
    (D/'replay.json').write_text(json.dumps(evidence,indent=2))

if __name__=='__main__': main()

