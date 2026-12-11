"""Classify the signed support at area 216 and the balanced ordered excess tables."""
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path
import json

D=Path(__file__).resolve().parent
X=tuple(range(7))
C=tuple(range(3))
GEOMS=[((0,1,2),(0,3,4),(0,5,6)),((0,1,2),(0,1,3),(4,5,6)),((0,1,2),(2,3,4),(4,5,6))]

def cochains():
    # A mod-two cocycle is fixed by its 15 faces through vertex zero.
    edges=list(combinations(X[1:],2))
    generators=[]
    triangles=list(combinations(X,3))
    for e in edges:
        generators.append(sum(1<<i for i,t in enumerate(triangles) if set(e)<=set(t)))
    dist=Counter()
    mask=0
    for k in range(1<<15):
        if k:
            # Consecutive Gray words differ at the lowest set bit of k.
            mask ^= generators[(k & -k).bit_length()-1]
        dist[mask.bit_count()]+=1
    assert dist[0]==1 and not any(dist[w] for w in (1,2,3,4,6)) and dist[5]==21
    return dict(sorted(dist.items()))

def signed_supports():
    # Normalize a supported face to 012. Each outside vertex needs at least one
    # additional face in its tetrahedron with 012, even over characteristic zero.
    faces=list(combinations(X,3))
    ids={t:1<<j for j,t in enumerate(faces)}
    tetra=[sum(ids[t] for t in combinations(q,3)) for q in combinations(X,4)]
    starts=set()
    for edges in product(tuple(combinations((0,1,2),2)),repeat=4):
        starts.add(ids[(0,1,2)]+sum(ids[e+(w,)] for e,w in zip(edges,range(3,7))))
    six={g|b for g in starts for b in ids.values() if not g&b}
    ans=[]
    for scope in (starts,six):
        legal=[g for g in scope if all((g&t).bit_count()!=1 for t in tetra)]
        anchors=[sorted(set.intersection(*(set(f) for f in faces if ids[f]&g))) for g in legal]
        ans.append(dict(tested=len(scope),no_singleton=len(legal),anchors=sorted(anchors)))
    assert ans[0]['anchors']==[[0,1],[0,2],[1,2]] and ans[1]['no_singleton']==0
    return ans

def classify(geom):
    stabilizer=[]
    orbit=set()
    for p in permutations(X):
        g=tuple(sorted(tuple(sorted(p[x] for x in t)) for t in geom))
        orbit.add(g)
        if g==geom:
            stabilizer.append(p)
    def norm(f):
        # f assigns to each triangle the common point and the common role.
        return tuple(f[t] for t in geom)
    assignments=set(product(*[list(product(t,C)) for t in geom]))
    result=[]
    while assignments:
        rep=min(assignments)
        classes=set()
        for p in stabilizer:
            gt=[tuple(sorted(p[x] for x in t)) for t in geom]
            for c in permutations(C):
                classes.add(norm({t:(p[x],c[a]) for t,(x,a) in zip(gt,rep)}))
        assert classes<=assignments
        assignments-=classes
        extras=sorted(q for t,(x,a) in zip(geom,rep) for q in permutations(t) if q[a]==x)
        assert len(extras)==6 and len(set(extras))==6
        result.append(dict(fixed=rep,mass=len(classes),extras=extras))
    return dict(triangles=geom,labeled_supports=len(orbit),stabilizer=len(stabilizer),profiles=result)

def main():
    sr=[classify(g) for g in GEOMS]
    total=sum(1 for a in combinations(combinations(X,3),3) if len(set().union(*a))==7)
    assert total==sum(g['labeled_supports'] for g in sr)==945
    assert [g['labeled_supports'] for g in sr]==[105,210,630]
    out=dict(binary_cocycles=cochains(),normalized_supports=signed_supports(),geometries=sr)
    (D/'designs.json').write_text(json.dumps(out,indent=1))
    print('geometry/orbits',[(g['labeled_supports'],len(g['profiles'])) for g in sr])
    print('small signed support check',[(k,v) for k,v in out['binary_cocycles'].items() if k<=8])
if __name__=='__main__':
    main()

