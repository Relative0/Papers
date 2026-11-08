"""Independent exact checks of trusted replacement records; standard library."""
from itertools import combinations, product
from pathlib import Path
import json,time

def edges(n,H):
    # Build from decoder conflicts, without difference-set simplification.
    return {(a,b) for a,b in combinations(range(n),2)
            if any(q!=r and (a+q)%n==(b+r)%n for q in H for r in H)}
def chromatic(n,E):
    neighbors=[set() for _ in range(n)]
    for a,b in E:neighbors[a].add(b);neighbors[b].add(a)
    order=sorted(range(n),key=lambda v:-len(neighbors[v]))
    for k in range(1,n+1):
        colors=[-1]*n
        def visit(i):
            if i==n:return tuple(colors)
            v=order[i]; forbidden={colors[w] for w in neighbors[v]}
            for c in range(min(k,1+max(colors,default=-1)+1)):
                if c not in forbidden:
                    colors[v]=c
                    ans=visit(i+1)
                    if ans:return ans
            colors[v]=-1
            return None
        answer=visit(0)
        if answer:return k,answer
    raise AssertionError
def decoder_valid(n,H,z):
    table={}
    for a in range(n):
        for q in H:
            key=(z[a],(a+q)%n)
            if key in table and table[key]!=q:return False
            table[key]=q
    return True
def row_code(n,h):
    k=n//h;c=(n+k-1)//k;d=k*c-n
    sizes=[c-1]*d+[c]*(k-d)
    assert min(sizes)>=h
    return tuple(col for size in sizes for col in range(size))

start=time.perf_counter(); interval=[]; arbitrary=0; encoder_cases=0
for n in range(1,13):
    for h in range(1,n+1):
        H=tuple(range(h));E=edges(n,H)
        k,z=chromatic(n,E);formula=(n+(n//h)-1)//(n//h)
        assert k==formula
        constructive=row_code(n,h)
        assert decoder_valid(n,H,constructive)
        assert max(constructive)+1==formula
        interval.append(dict(n=n,h=h,chi=k,code=constructive))
for n in range(1,8):
    for mask in range(1,1<<n):
        H=tuple(q for q in range(n) if mask>>q&1)
        E=edges(n,H);k,z=chromatic(n,E)
        assert decoder_valid(n,H,z)
        arbitrary+=1
        # Exhaustively compare direct decoder with graph validity for small codes.
        if n<=5:
            for z2 in product(range(3),repeat=n):
                assert decoder_valid(n,H,z2)==all(z2[a]!=z2[b] for a,b in E)
                encoder_cases+=1
result=dict(status='PASS',interval_cases=len(interval),arbitrary_subset_cases=arbitrary,
            direct_encoder_graph_comparisons=encoder_cases,intervals=interval,
            compression_example_10_3=row_code(10,3),seconds=time.perf_counter()-start)
Path(__file__).with_name('reviewer_checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='intervals'},indent=2))
