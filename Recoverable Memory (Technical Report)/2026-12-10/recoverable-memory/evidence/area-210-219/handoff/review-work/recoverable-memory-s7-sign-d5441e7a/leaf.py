"""All decompositions of a once-repeated six-point ordered-pair table into six row rectangles."""
from itertools import product,permutations,combinations
from collections import Counter
from pathlib import Path
import json
D=Path(__file__).resolve().parent
def main():
    n=range(6); pairs=list(permutations(n,2)); target=[1+int(e==(0,1)) for e in pairs]
    rows=[]
    for w in product(range(3),repeat=6):
        B={y for y in n if w[y]==0}; C={y for y in n if w[y]==1}
        # Denominator-6 value of 1_C^T (J-I+E_01)^(-1) 1_B.
        a,b=len(B),len(C)
        val=a*b+b*(1 in B)+a*(0 in C)-5*((1 in B) and (0 in C))
        if val==6:
            rows.append((w,tuple(i for i,(p,q) in enumerate(pairs) if p in B and q in C)))
    by=[[j for j,(_,box) in enumerate(rows) if i in box] for i in range(30)]
    nodes=0; solutions=set()
    def visit(left,used):
        nonlocal nodes
        nodes+=1
        if len(used)==6:
            if not any(left):solutions.add(tuple(sorted(used)))
            return
        best=None
        for i,v in enumerate(left):
            if v:
                opts=[j for j in by[i] if j not in used and all(left[c] for c in rows[j][1])]
                if len(opts)<v:return
                if best is None or len(opts)<len(best):best=opts
        if best is None:return
        for j in best:
            z=left.copy()
            for c in rows[j][1]:z[c]-=1
            visit(z,used+(j,))
    visit(target,())
    counts=Counter(tuple(sorted(len(rows[j][1]) for j in s)) for s in solutions)
    print('eligible',len(rows),'search nodes',nodes,'partitions',len(solutions),'by shape',counts)
    (D/'leaf.json').write_text(json.dumps(dict(eligible_rows=len(rows),nodes=nodes,solutions=len(solutions),
          templates=[[rows[j][0] for j in s] for s in sorted(solutions)], area_multisets=[(k,v) for k,v in counts.items()],
          witness=[[rows[j][0] for j in next(iter(solutions))]] if solutions else []),indent=2))
if __name__=='__main__':main()


