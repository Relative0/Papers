"""Check integer separators by combining balanced and exceptional statistics in blocks."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
from collections import Counter
from hashlib import sha256
from itertools import product,permutations
from pathlib import Path
import json
import numpy as np

D=Path(__file__).resolve().parent
B=D.parent
NOTE=B/'atlas-rollout-20261125'/'RM-DREAMER-ROUND-9-PRIVATE.md'
TYPES=[(3,2,2),(2,3,2),(2,2,3),(1,3,3),(3,1,3),(3,3,1)]
LOW=np.array([30,37,36,36]*3,dtype=np.int64)
def load_note():
    raw=NOTE.read_bytes()
    assert sha256(raw).hexdigest()=='84f7a70b8b3dd0e009e3602de1c0079b40cb64ef7bbdab4e7da64326c2a63f9f'
    out=[]
    for line in raw.decode('utf-8-sig').splitlines():
        if ' | ' not in line or not line[0].isdigit(): continue
        m,o,c,minimum,w=(list(map(int,part.split(','))) for part in line.split(' | '))
        assert len(m)==6 and len(w)==18
        out.append((m,o[0],c[0],minimum[0],w))
    assert len(out)==11
    return out

def contributions():
    a=np.zeros((18,12),dtype=np.int64)
    for t,shape in enumerate(TYPES):
        word=[i for i in range(3) for _ in range(shape[i])]
        for i in range(3):
            x=word.index(i)
            j,k=[z for z in range(3) if z!=i]
            arcs=[(u,v) for u,v in permutations([z for z in range(7) if z!=x],2)
                  if (word[u],word[v])==(j,k)]
            A=len(arcs)
            parity=[sum(n+n%2 for n in Counter(edge[s] for edge in arcs).values()) for s in (0,1)]
            a[6*i+t,4*i:4*i+4]=(A,A+1,*parity)
    return a

def block(m,indices,C,w):
    choices=[[(a,b,n-a-b) for a in range(n+1) for b in range(n+1-a)] for n in [m[t] for t in indices]]
    alloc=np.array(list(product(*choices)),dtype=np.int64).transpose(0,2,1).reshape(-1,9)
    idx=[i*6+t for i in range(3) for t in indices]
    return alloc@C[idx], alloc@w[idx], alloc

def relabel(m):
    return {tuple(m[TYPES.index(tuple(t[i] for i in perm))] for t in TYPES)
            for perm in permutations(range(3))}
def compositions(n):
    return [(a,b,n-a-b) for a in range(n+1) for b in range(n+1-a)]
def global_ok(m):
    area=sum(n*t[0]*t[1]*t[2] for t,n in zip(TYPES,m))
    return all(area+sum(n*t[(i+1)%3]*t[(i+2)%3]*(t[i]%2) for t,n in zip(TYPES,m))>=252 for i in range(3))

def main():
    C=contributions()
    global_set={a+b for a,b in product(compositions(16),compositions(3)) if global_ok(a+b)}
    covered=set(); results=[]
    for m,orbit_count,c,minimum,weights in load_note():
        w=np.array(weights,dtype=np.int64)
        g=np.array([m[t]*TYPES[t][i] for i in range(3) for t in range(6)],dtype=np.int64)
        # Exact signed int64. The small input ranges bound every intermediate below 10^7.
        left,wl,lv=block(m,[0,1,2],C,w)
        right,wr,rv=block(m,[3,4,5],C,w)
        checked=len(left)*len(right); count=0; best=None
        witness=None
        for rid,(stats,score) in enumerate(zip(right,wr)):
            ok=np.all(left>=LOW-stats,axis=1)
            ct=int(np.count_nonzero(ok)); count+=ct
            if ct:
                value=int(7*(wl[ok].min()+score)-g@w)
                if best is None or value<best:
                    best=value
                    lid=np.flatnonzero(ok)[np.argmin(wl[ok])]
                    witness=np.concatenate((lv[lid].reshape(3,3),rv[rid].reshape(3,3)),axis=1).tolist()
        orb=relabel(m)
        assert not covered&orb and len(orb)==orbit_count
        covered.update(orb)
        assert count==c and best>0
        assert sum(w[6*i+t]*(7*witness[i][t]-m[t]*TYPES[t][i]) for i in range(3) for t in range(6))==best
        results.append(dict(m=m,orbit=sorted(orb),w=weights,local_count=count,min_slack=best,stated_minimum=minimum,attainer=witness,assignments=checked))
    assert covered==global_set and len(covered)==57
    raw=(B/'recoverable-memory-s7-c360b3cc'/'verified.json').read_bytes()
    assert sha256(raw).hexdigest()=='557eee6085428151cef46d62fc33cf942199ef42fd0673c9e714265ccfccc077'
    rows=[tuple(map(int,s)) for s in json.loads(raw)['rows']]
    assert len(rows)==21 and all(any(tuple(s[y] for y in t)==(0,1,2) for s in rows) for t in permutations(range(7),3))
    freq=Counter(tuple(r.count(i) for i in range(3)) for r in rows)
    actual=[]
    for x in range(7):
        v=np.array([sum(r[x]==i and tuple(r.count(l) for l in range(3))==t for r in rows) for i in range(3) for t in TYPES])
        assert np.all(v@C>=LOW)
        actual.append(v)
    assert np.array_equal(np.sum(actual,axis=0),[freq[t]*t[i] for i in range(3) for t in TYPES])
    (D/'separators.json').write_text(json.dumps(dict(checks=results,covered=sorted(covered),
        positive_rows=21,positive_triples=210,positive_histories=sum(3 for g in permutations(range(7)) if any(tuple(r[g[q]] for q in range(3))==(0,1,2) for r in rows))),indent=2))
    print('representatives',len(results),'orbit union',len(covered),'minima',[r['min_slack'] for r in results],
          'local counts',[r['local_count'] for r in results])
if __name__=='__main__': main()

