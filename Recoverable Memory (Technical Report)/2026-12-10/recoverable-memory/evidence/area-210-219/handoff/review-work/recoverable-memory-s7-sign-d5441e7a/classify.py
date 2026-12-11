"""Finite sign checks, orbit representatives for the four excesses and row-shape types."""
from collections import Counter, deque
from itertools import combinations, combinations_with_replacement, permutations, product
from math import prod, comb
from pathlib import Path
import json
P=Path(__file__).resolve().parent
N=range(7); tri=list(permutations(N,3)); un=list(combinations(N,3)); tetra=list(combinations(N,4))
def sign(t):
    return 0 if len(set(t))<3 else (-1)**sum(a>b for a,b in combinations(t,2))
def cobound(f,q):
    return sum((-1)**j*f.get(q[:j]+q[j+1:],0) for j in range(4))
def check_small():
    for w in product(range(3),repeat=4):
        assert sum((-1)**j*sign(w[:j]+w[j+1:]) for j in range(4))==0
    # Normalize a nonzero support face to 012 with coefficient +1.
    stars=[]
    for pairs in product(combinations((0,1,2),2),repeat=4):
        for coefs in product((-1,1),repeat=4):
            f={(0,1,2):1}
            for x,pair,c in zip(range(3,7),pairs,coefs): f[pair+(x,)]=c
            if not any(cobound(f,q) for q in tetra):
                anchors=set.intersection(*(set(t) for t in f))
                assert len(anchors)==2
                a,b=sorted(anchors)
                direction={sgn*sign((a,b,next(iter(set(t)-anchors)))) for t,sgn in f.items()}
                assert len(direction)==1
                stars.append(dict(anchor=[a,b],direction=direction.pop()))
    assert len(stars)==3
    return stars

def surplus_orbits():
    # On each underlying triangle a balanced pair consists of one permutation of each sign.
    id_of={t:i for i,t in enumerate(tri)}
    pairs={}
    for t in un:
        pp=list(permutations(t))
        pairs[t]=[(id_of[x],id_of[y]) for x in pp for y in pp if sign(x)==1 and sign(y)==-1]
    profiles=set()
    for a,b in combinations_with_replacement(un,2):
        for x,y in product(pairs[a],pairs[b]): profiles.add(tuple(sorted(x+y)))
    total=len(profiles)
    gens=[]
    for p,q in [(tuple((i+1)%7 for i in N),(0,1,2)),((1,0,2,3,4,5,6),(0,1,2)),
                (tuple(N),(1,2,0)),(tuple(N),(1,0,2))]:
        gens.append([id_of[tuple(p[t[j]] for j in q)] for t in tri])
    reps=[]
    for rep in sorted(profiles):
        if rep not in profiles: continue
        todo=[rep]; profiles.remove(rep); size=1
        while todo:
            x=todo.pop()
            for perm in gens:
                y=tuple(sorted(perm[i] for i in x))
                if y in profiles: profiles.remove(y);todo.append(y);size+=1
        tt=[tri[i] for i in rep]
        points=sorted(set().union(*map(set,tt)))
        assert len(points)<=6
        reps.append(dict(triples=tt,orbit=size,missing_points=sorted(set(N)-set(points)),overlap=6-len(points)))
    assert total==49455 and sum(r['orbit'] for r in reps)==total
    return reps

def weak(n,k):
    if k==1: yield (n,);return
    for a in range(n+1):
        for tail in weak(n-a,k-1):yield (a,)+tail

def shape_classes():
    types=[(5,1,1),(4,2,1),(3,3,1),(3,2,2)]
    groups=[sorted(set(permutations(t))) for t in types]
    ordered=sum(groups,[])
    perms=[[ordered.index(tuple(t[i] for i in p)) for t in ordered] for p in permutations(range(3))]
    out=[]
    for m in weak(20,4):
        if sum(n*prod(t) for n,t in zip(m,types))!=214: continue
        # Burnside on the multiplicities of ordered fiber types within each shape.
        f=[]
        for perm in perms:
            total=1;offset=0
            for n,group in zip(m,groups):
                k=len(group);vis=set();cycles=[]
                for s in range(offset,offset+k):
                    if s in vis:continue
                    a=s;l=0
                    while a not in vis:
                        vis.add(a);l+=1;a=perm[a]
                    cycles.append(l)
                coeff=[1]+[0]*n
                for l in cycles:
                    for j in range(l,n+1): coeff[j]+=coeff[j-l]
                total*=coeff[n];offset+=k
            f.append(total)
        assert sum(f)%6==0
        out.append(dict(shape_counts=m,ordered_vectors=f[0],label_orbits=sum(f)//6,fixed=f))
    return out

if __name__=='__main__':
    s=check_small();r=surplus_orbits();h=shape_classes()
    result=dict(stars=s,canonical_214=r,shape_counts_214=h,counts_by_overlap=dict(Counter(v['overlap'] for v in r)),
                profiles_214=sum(v['orbit'] for v in r),star_check_assignments=1296,four_point_colorings=81)
    (P/'classes.json').write_text(json.dumps(result,indent=2))
    print('orbits',len(r),result['counts_by_overlap'],'shape rows',h)

