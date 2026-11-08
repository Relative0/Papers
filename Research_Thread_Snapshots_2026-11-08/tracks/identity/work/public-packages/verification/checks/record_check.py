from itertools import product,combinations
from pathlib import Path
import json,hashlib,time

def graph(n,H):
    return {(a,b) for a,b in combinations(range(n),2)
            if any(q!=r and (a+q)%n==(b+r)%n for q in H for r in H)}
def valid(n,H,z):
    d={}
    for a in range(n):
        for q in H:
            key=(z[a],(a+q)%n)
            if key in d and d[key]!=q:return False
            d[key]=q
    return True
def coloring(n,E):
    adj=[set() for _ in range(n)]
    for a,b in E:adj[a].add(b);adj[b].add(a)
    order=sorted(range(n),key=lambda x:-len(adj[x]))
    for k in range(1,n+1):
        z=[-1]*n
        def dfs(i):
            if i==n:return True
            v=order[i];used={z[w] for w in adj[v]}
            for c in range(min(k,1+max(z,default=-1)+1)):
                if c not in used:
                    z[v]=c
                    if dfs(i+1):return True
                    z[v]=-1
            return False
        if dfs(0):return k,z
def rows(n,h):
    k=n//h;c=(n+k-1)//k;short=k*c-n
    lengths=[c-1]*short+[c]*(k-short)
    z=[]
    for length in lengths:z.extend(range(length))
    assert min(lengths)>=h and len(z)==n
    return c,z,lengths

if __name__=='__main__':
    start=time.perf_counter();base=Path(__file__).resolve().parents[3]
    # Hash every earlier iteration output/source file, including archives.
    old=[base/'iteration_01',base/'outputs/iteration_01',base/'outputs/iteration_02']
    before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for folder in old for p in folder.rglob('*') if p.is_file()}
    oracle=0;all_H=0;interval=0;examples=[]
    for n in range(1,7):
        for mask in range(1,1<<n):
            H=[q for q in range(n) if mask>>q&1];E=graph(n,H)
            k,z=coloring(n,E);assert valid(n,H,z);all_H+=1
            if n<=4:
                # All n-symbol assignments include every encoding up to relabeling.
                for z0 in product(range(n),repeat=n):
                    assert valid(n,H,z0)==all(z0[a]!=z0[b] for a,b in E)
                    oracle+=1
    for n in range(1,41):
        for h in range(1,n+1):
            c,z,lengths=rows(n,h);assert valid(n,list(range(h)),z)
            if n<=12:assert coloring(n,graph(n,range(h)))[0]==c
            interval+=1
            if (n,h) in [(5,2),(6,2),(10,3),(12,3),(12,5)]:
                examples.append(dict(n=n,h=h,symbols=c,record=z,row_lengths=lengths))
    # Same-size promises can have different costs.
    for H,expected in [([0,1,2],3),([0,1,3],6)]:
        k,z=coloring(6,graph(6,H));assert k==expected and valid(6,H,z)
        examples.append(dict(n=6,H=H,symbols=k,record=z))
    after={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in before}
    assert before==after
    out=dict(status='PASS',date='2026-11-04',all_nonempty_promises_n_le_6=all_H,
             direct_encoder_comparisons_n_le_4=oracle,interval_constructions_n_le_40=interval,
             exact_chromatic_interval_cases_n_le_12=78,examples=examples,
             inherited_file_count=len(before),inherited_sha256=before,seconds=time.perf_counter()-start)
    Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k!='inherited_sha256'},indent=2))
