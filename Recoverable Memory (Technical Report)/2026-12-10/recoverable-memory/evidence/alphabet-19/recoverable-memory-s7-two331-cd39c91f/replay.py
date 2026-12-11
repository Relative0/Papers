"""Replay without the support-search or Hall implementation: count actual pair incidences,
split the balanced rows by type, then enumerate second exceptional words on seven points."""
from collections import Counter
from itertools import permutations, combinations, product
from pathlib import Path
from hashlib import sha256
import json
D=Path(__file__).resolve().parent
balanced=[(3,2,2),(2,3,2),(2,2,3)]
def coefficients(shape,i):
    r=[q for q in range(3) for _ in range(shape[q])]
    j,k=[z for z in range(3) if z!=i]
    x=r.index(i)
    arcs=[(y,z) for y,z in permutations([p for p in range(7) if p!=x],2)
          if (r[y],r[z])==(j,k)]
    degrees=[[sum(pair[t]==p for pair in arcs) for p in range(7) if p!=x] for t in (0,1)]
    return tuple(sum(n+(n%2) for n in deg) for deg in degrees)+(len(arcs),1+len(arcs))

def words(s):
    for a in combinations(range(7),s[0]):
        for b in combinations([y for y in range(7) if y not in a],s[1]):
            yield tuple(0 if y in a else 1 if y in b else 2 for y in range(7))
def check(types,ns):
    # Infer upper bounds by applying the minimum to the residual six points.
    floors=(36,36,30,37)
    opts={}
    for i in range(3):
        target=[t[i]*n for t,n in zip(types,ns)]
        coef=[coefficients(t,i) for t in types]
        for h in product(*(range(n+1) for n in ns)):
            flags=tuple(sum(a*c[j] for a,c in zip(h,coef))>=m and
                        sum((n-a)*c[j] for n,a,c in zip(target,h,coef))>=6*m
                        for j,m in enumerate(floors))
            if all(flags[:2]):
                opts[i,h]=3 if all(flags) else 2 if all(flags[:3]) else 1
    masks={k:set() for k in range(1,4)}
    bs=[[(a,b,n-a-b) for a in range(n+1) for b in range(n+1-a)] for n in ns[2:]]
    balanced_splits=[tuple(zip(*packet)) for packet in product(*bs)]
    for a,b in product(range(3),repeat=2):
        tabs=[{h[2:]:score for (q,h),score in opts.items()
               if q==i and h[:2]==(int(a==i),int(b==i))} for i in range(3)]
        best=0
        for u,v,w in balanced_splits:
            best=max(best,min(tabs[0].get(u,0),tabs[1].get(v,0),tabs[2].get(w,0)))
            if best==3: break
        for k in range(1,best+1): masks[k].add((a,b))
    first=next(words(types[0]))
    second=list(words(types[1]))
    assert len(second)==140 and len(set(second))==140
    return masks,{k:sum(all(pair in support for pair in zip(first,w)) for w in second)
                  for k,support in masks.items()}

def main():
    raw=(D.parent/'recoverable-memory-s7-slices-d5f52074'/'profiles.json').read_bytes()
    assert sha256(raw).hexdigest()=='6d047cf1c5a09ca828db763595ece819ccd0a6db7727537866fb901b6ceaa6f2'
    data=json.loads(raw)
    claimed=json.loads((D/'screen.json').read_text())
    out=[]
    for v in data['vectors']:
        if v['shape']!=[0,0,2,17] or not v['passes_slice']: continue
        d={tuple(t):n for t,n in zip(data['types'],v['counts']) if n}
        ex=sorted(t for t,n in d.items() for _ in range(n) if min(t)==1)
        ns=[1,1]+[d.get(t,0) for t in balanced]
        masks,passed=check(ex+balanced,ns)
        claim=next(r for r in claimed if r['exceptional']==list(map(list,ex)) and r['balanced']==ns[2:])
        for tag,k in [('parity',1),('full',3)]:
            assert masks[k]==set(map(tuple,claim[tag]['support']))
            h=claim[tag]['hall']
            if h:
                adj=sorted({b for a,b in masks[k] if a in h['subset']})
                assert adj==h['neighbors'] and sum(ex[0][j] for j in h['subset'])==h['need']>h['have']==sum(ex[1][j] for j in adj)
            assert (passed[k]==0)==bool(h)
        out.append(dict(exceptional=ex,balanced=ns[2:],second_words=140,passing=passed,
                        supports={k:sorted(m) for k,m in masks.items()}))
    assert len(out)==27 and all(t['passing'][3]==0 for t in out)
    # Positive control: append two explicit exceptional rows to the known cyclic cover.
    raw=(D.parent/'recoverable-memory-s7-c360b3cc'/'verified.json').read_bytes()
    assert sha256(raw).hexdigest()=='557eee6085428151cef46d62fc33cf942199ef42fd0673c9e714265ccfccc077'
    base=[tuple(map(int,r)) for r in json.loads(raw)['rows']]
    exc=[(0,0,0,1,1,1,2),(1,2,0,0,2,0,2)]
    allrows=exc+base
    assert all(any(tuple(w[y] for y in t)==(0,1,2) for w in allrows) for t in permutations(range(7),3))
    es=[tuple(w.count(i) for i in range(3)) for w in exc]
    sup,good=check(es+balanced,[1,1,21,0,0])
    assert set(zip(*exc))<=sup[3] and good[3]>0
    (D/'replay.json').write_text(json.dumps(dict(orientations=out,control_word_count=good[3],control_triples=210),indent=2))
    print('Exclusions by parity, +area, +rank:',[sum(t['passing'][k]==0 for t in out) for k in (1,2,3)])
    print('Complete margin replays:',140*27,'positive control:',good)
if __name__=='__main__': main()

