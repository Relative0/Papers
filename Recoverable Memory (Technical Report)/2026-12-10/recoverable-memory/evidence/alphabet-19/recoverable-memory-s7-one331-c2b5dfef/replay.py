"""Independent direct replay of every labeling using explicit pairs from the decoder rows."""
from itertools import permutations,product
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json, time
D=Path(__file__).resolve().parent

def pair_credit(shape,i):
    word=[q for q,n in enumerate(shape) for _ in range(n)]
    x=word.index(i)
    j,k=[q for q in range(3) if q!=i]
    edges=[(a,b) for a,b in permutations(range(7),2) if x not in (a,b) and word[a]==j and word[b]==k]
    return [sum(v+(v%2) for v in Counter(e[t] for e in edges).values()) for t in (0,1)]

def admissible(types,counts,anchor):
    sets=[]
    for i in range(3):
        weights=[pair_credit(t,i) for t in types]
        required=tuple(n*t[i] for t,n in zip(types,counts))
        accepted=set()
        for h in product(*(range(n+1) for n in counts)):
            if h[0]!=int(i==anchor): continue
            for z in (0,1):
                used=sum(k*w[z] for k,w in zip(h,weights))
                left=sum((n-k)*w[z] for n,k,w in zip(required,h,weights))
                if used<36 or left<216: break
            else: accepted.add(h)
        sets.append(accepted)
    return sets

def main():
    raw=(D.parent/'recoverable-memory-s7-slices-d5f52074'/'profiles.json').read_bytes()
    assert sha256(raw).hexdigest()=='6d047cf1c5a09ca828db763595ece819ccd0a6db7727537866fb901b6ceaa6f2'
    profiles=json.loads(raw); out=[]
    for item in profiles['vectors']:
        if not (item['passes_slice'] and item['shape']==[0,0,1,18]): continue
        nums={tuple(t):n for t,n in zip(profiles['types'],item['counts']) if n}
        special=next(t for t in nums if 1 in t)
        types=[special,(3,2,2),(2,3,2),(2,2,3)]
        counts=[nums[t] for t in types]
        anchor=max((i for i in range(3) if special[i]==3),key=lambda i:counts[1+i])
        sets=admissible(types,counts,anchor)
        packets=[[(a,b,n-a-b) for a in range(n+1) for b in range(n+1-a)] for n in counts[1:]]
        first=tuple(int(i==anchor) for i in range(3))
        tried=valid=0
        for p in product(*packets):
            tried+=1
            if all(v in allowed for v,allowed in zip(zip(first,*p),sets)): valid+=1
        assert valid==0
        out.append(dict(types=types,counts=counts,anchor=anchor,examined=tried,survive=valid))
    assert len(out)==9 and sum(v['examined'] for v in out)==192864
    path=D.parent/'recoverable-memory-s7-c360b3cc'/'verified.json'
    assert sha256(path.read_bytes()).hexdigest()=='557eee6085428151cef46d62fc33cf942199ef42fd0673c9e714265ccfccc077'
    control=[(0,0,0,1,1,1,2)]+[tuple(map(int,w)) for w in json.loads(path.read_bytes())['rows']]
    assert all(any((w[a],w[b],w[c])==(0,1,2) for w in control) for a,b,c in permutations(range(7),3))
    for anchor in range(3):
        sets=admissible([(3,3,1),(3,2,2)],[1,21],anchor)
        for x in range(7):
            if control[0][x]!=anchor: continue
            for i in range(3):
                assert (int(anchor==i),sum(w[x]==i for w in control[1:])) in sets[i]
    (D/'replay.json').write_text(json.dumps(dict(results=out,control_rows=22,control_triples=210,
       control_points=7,control_anchors=3),indent=2)+'\n')
    print(len(out),'orientations;',sum(v['examined'] for v in out),'assignments; zero surviving; control passed.')
if __name__=='__main__': main()

