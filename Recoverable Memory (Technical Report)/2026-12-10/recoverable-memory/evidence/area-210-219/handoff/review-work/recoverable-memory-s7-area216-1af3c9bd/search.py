"""Exact joins of six-row slices. A full target search follows any surviving join."""
from collections import Counter
from functools import lru_cache
from itertools import permutations,product
from pathlib import Path
from time import monotonic
import json
D=Path(__file__).resolve().parent
X=tuple(range(7)); C=(0,1,2)
words=[w for w in product(C,repeat=7) if len(set(w))==3]
wid={w:i for i,w in enumerate(words)}
ts=list(permutations(X,3)); tid={t:i for i,t in enumerate(ts)}
ALL=(1<<210)-1
rect=[sum(1<<tid[t] for t in product(*[[x for x in X if w[x]==i] for i in C])) for w in words]
fiber=[[sum(1<<j for j,w in enumerate(words) if w[x]==i) for i in C] for x in X]
templates={t['kind']:t['options'] for t in json.loads((D/'templates.json').read_text())}

def items(mask):
    while mask:
        b=mask & -mask
        yield b.bit_length()-1
        mask^=b

@lru_cache(None)
def lifted(x,i,t,kind):
    others=[c for c in C if c!=i]
    coords=[t[c] for c in others]+[z for z in X if z not in t]
    palette=others+[i]
    @lru_cache(None)
    def lift(s):
        w=[i]*7
        for y,v in zip(coords,s):w[y]=palette[int(v)]
        return wid[tuple(w)]
    return tuple(sum(1<<lift(w) for w in opt) for opt in templates[kind])

def advance(seen,twice,new,extras):
    for j in items(new):
        overlap=rect[j]&seen
        if overlap & (~extras | twice):
            return None
        twice|=overlap;seen|=rect[j]
    return seen,twice

class Cutoff(Exception):pass
def solve(g,profile,seconds=2,node_cap=100000):
    start=monotonic()
    extras=[tuple(t) for t in profile['extras']]
    extra=sum(1<<tid[t] for t in extras)
    leaves=[x for x in X if sum(x in t for t in g)==1]
    domains={}
    for x in leaves:
        ex=[t for t in extras if x in t]
        assert len(ex)==2
        groups=sorted(set(t.index(x) for t in ex))
        opts=[]
        for i in groups:
            local=[t for t in ex if t[i]==x]
            opts.extend((i,o) for o in lifted(x,i,local[0],len(local)))
        assert len(opts)==144
        domains[x]=opts
    nodes=0;visited=Counter();fill_nodes=0;best_depth=0
    def tick():
        nonlocal nodes
        nodes+=1
        if nodes>node_cap or monotonic()-start>seconds:raise Cutoff()
    def fill(used,closed,seen,twice):
        nonlocal fill_nodes
        tick();fill_nodes+=1
        slots=20-used.bit_count()
        if seen==ALL and twice==extra:return used if slots==0 else None
        if slots<=0:return None
        pending=(ALL^seen) | (extra^twice)
        if (ALL^seen).bit_count()+(extra^twice).bit_count()>12*slots:return None
        candidates=[j for j in range(len(words)) if (1<<j)&(closed|used)==0 and rect[j]&seen&(~extra|twice)==0]
        best=None
        for z in items(pending):
            options=[j for j in candidates if rect[j] & (1<<z)]
            if not options:return None
            if best is None or len(options)<len(best):best=options
        for j in best:
            res=advance(seen,twice,1<<j,extra)
            if res:
                found=fill(used|1<<j,closed,*res)
                if found is not None:return found
        return None
    def join(pos,used,closed,seen,twice):
        nonlocal best_depth
        tick();visited[pos]+=1;best_depth=max(best_depth,pos)
        if pos==len(leaves):return fill(used,closed,seen,twice)
        x=leaves[pos]
        for i,o in domains[x]:
            if (used & fiber[x][i] & ~o) or ((o & ~used) & closed):continue
            u=used|o
            if u.bit_count()>20:continue
            scored=advance(seen,twice,o & ~used,extra)
            if scored:
                found=join(pos+1,u,closed|fiber[x][i],*scored)
                if found is not None:return found
        return None
    try:
        ans=join(0,0,0,0,0)
        status='found' if ans is not None else 'exhausted'
    except Cutoff:
        ans=None;status='cutoff'
    witness=None
    if ans is not None:
        witness=[words[i] for i in items(ans)]
        assert len(witness)==20
        assert all(sum(all(w[x]==i for i,x in enumerate(t)) for w in witness)==1+(t in extras) for t in ts)
    return dict(status=status,leaves=leaves,visits=[visited[i] for i in range(len(leaves)+1)],
                nodes=nodes,fill_nodes=fill_nodes,rows=witness)
if __name__=='__main__':
    cases=json.loads((D/'designs.json').read_text())['geometries']
    out=[]
    for j,g in enumerate(cases):
        block=[solve(g['triangles'],p) for p in g['profiles']]
        out.append(block)
        (D/'search.json').write_text(json.dumps(out,indent=1))
        print('geometry',j,'status',Counter(r['status'] for r in block),
              'total nodes',sum(r['nodes'] for r in block),'fill nodes',sum(r['fill_nodes'] for r in block),flush=True)

