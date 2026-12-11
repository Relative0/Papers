"""Exhaust every induced order retaining the four exclusive states of the parent."""
import json
from collections import Counter
from itertools import combinations
from array import array
from audit import D,CORE,lt,relation,worlds,mod2

def eulers(vertices,r,indices):
    # A chain survives precisely for subsets containing all its split labels.
    coeff=Counter()
    nexts={v:[w for w in vertices if lt(v,w,r)] for v in vertices}
    def extend(v,mask,sign):
        mask|=indices.get(v[0],0)
        coeff[mask]+=sign
        for w in nexts[v]:extend(w,mask,-sign)
    for v in vertices:extend(v,0,1)
    N=1<<len(indices)
    values=array('i',[0])*N
    for m,k in coeff.items():values[m]=k
    step=1
    while step<N:
        for start in range(0,N,2*step):
            for j in range(start,start+step):values[j+step]+=values[j]
        step*=2
    return values
def main():
    raw=json.loads((D/'inputs/endpoint-raw.json').read_text())
    vs,r=relation(raw);bits=raw['allowed_bits'];sp=[v for v in vs if len(bits[v])==2]
    ids={v:1<<i for i,v in enumerate(sp)};ws=worlds(vs,r,bits)
    core=[(v,int(i>=2)) for i,v in enumerate(CORE)]
    tests=[('refined',ws,1)]
    for k in (4,2,3):
        for c in combinations(core,k):
            if c[0][1]==c[-1][1]:continue
            tests.append((str(c),[w for w in ws if all(lt(w,u,r) or lt(u,w,r) for u in c)],0 if k==4 else 2 if c==(core[0],core[-1]) else 1))
    remaining=list(range(1<<len(sp)));screens=[]
    for label,verts,expected in tests:
        values=eulers(verts,r,ids)
        remaining=[i for i in remaining if values[i]==expected]
        screens.append([label,len(remaining)])
    survivors=[];counts=Counter()
    for mask in remaining:
        subset=[v for v in vs if v not in ids or ids[v]&mask]
        profile=mod2(subset,r,bits)
        counts[str(profile)]+=1
        if profile=={'2':1,'3':1}:survivors.append(dict(mask=mask,states=len(subset)))
    out=dict(total=2**len(sp),split_order=sp,screens=screens,mod2_counts=counts,survivors=survivors)
    (D/'deletions.json').write_text(json.dumps(out,indent=1)+'\n')
    print(out)
if __name__=='__main__':main()
