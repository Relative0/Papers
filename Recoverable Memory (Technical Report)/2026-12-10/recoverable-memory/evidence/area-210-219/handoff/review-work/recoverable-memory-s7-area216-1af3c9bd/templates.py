"""List all possible six rectangles at a leaf, with one or two repeated cells."""
from fractions import Fraction
from itertools import product
from collections import Counter
from pathlib import Path
import json
D=Path(__file__).resolve().parent
def inverse(m):
    a=[[Fraction(v) for v in row]+[Fraction(i==j) for j in range(6)] for i,row in enumerate(m)]
    for i in range(6):
        h=next(h for h in range(i,6) if a[h][i])
        a[i],a[h]=a[h],a[i]
        den=a[i][i]
        a[i]=[v/den for v in a[i]]
        for j in range(6):
            if j!=i:
                c=a[j][i];a[j]=[u-c*v for u,v in zip(a[j],a[i])]
    return [r[6:] for r in a]
def generate(kind):
    m=[[int(i!=j)+int((i,j)==(0,1))+int(kind==2 and (i,j)==(1,0)) for j in range(6)] for i in range(6)]
    inv=inverse(m)
    d=next(n for n in range(1,61) if all((v*n).denominator==1 for r in inv for v in r))
    A=[[int(v*d) for v in row] for row in inv]
    assert all(sum(m[i][k]*A[k][j] for k in range(6))==d*(i==j) for i in range(6) for j in range(6))
    words=[];slices=[]
    for w in product(range(3),repeat=6):
        b=[i for i,c in enumerate(w) if c==0];c=[i for i,h in enumerate(w) if h==1]
        if sum(A[i][j] for i in c for j in b)==d:
            words.append(''.join(map(str,w)))
            slices.append(tuple(x*6+y for x in b for y in c))
    by=[[j for j,t in enumerate(slices) if z in t] for z in range(36)]
    nodes=0;answers=set()
    def dfs(rem,taken):
        nonlocal nodes
        nodes+=1
        if len(taken)==6:
            if sum(rem)==0:answers.add(tuple(sorted(words[i] for i in taken)))
            return
        best=None
        for z,k in enumerate(rem):
            if k>0:
                opts=[j for j in by[z] if j not in taken and all(rem[u] for u in slices[j])]
                if len(opts)<k:return
                if best is None or len(opts)<len(best):best=opts
        if best is None:return
        for j in best:
            a=rem.copy()
            for z in slices[j]:a[z]-=1
            dfs(a,taken+[j])
    dfs(sum(m,[]),[])
    return dict(kind=kind,scale=d,scaled_inverse=A,eligible=len(words),nodes=nodes,options=sorted(answers))
if __name__=='__main__':
    result=[generate(k) for k in (1,2)]
    print('leaf options',[(r['kind'],r['eligible'],r['nodes'],len(r['options'])) for r in result])
    (D/'templates.json').write_text(json.dumps(result,indent=1))

