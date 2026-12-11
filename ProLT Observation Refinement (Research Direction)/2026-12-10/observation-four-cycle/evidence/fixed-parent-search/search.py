"""Bounded exact split-pair quotient graph, with necessary Euler tests and isomorphism keys."""
from pathlib import Path
from itertools import combinations
from collections import Counter,deque
import argparse,hashlib,json,sys,time
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D/'inputs'),str(D/'inputs/fourcycle')]
from orders import closure,quotient
import replay,links

def canonical(vs,r,bits):
    def refine(part):
        while True:
            groups=[]
            for cell in part:
                split={}
                for x in cell:
                    key=tuple((sum((x,y) in r for y in g),sum((y,x) in r for y in g)) for g in part)
                    split.setdefault(key,[]).append(x)
                groups.extend(split[k] for k in sorted(split))
            if len(groups)==len(part):return groups
            part=groups
    def label(part):
        part=refine(part)
        for i,g in enumerate(part):
            if len(g)>1:
                return min(label(part[:i]+[[v],[w for w in g if w!=v]]+part[i+1:]) for v in g)
        seq=[g[0] for g in part]
        return ''.join('1' if (a,b) in r else '0' for a in seq for b in seq)
    return label([[v] for v in sorted(vs) if len(bits[v])==1]+[[v for v in vs if len(bits[v])==2]])

def euler_ok(vs,r,bits):
    # Sort topologically by strict predecessor count; bit order breaks within-state ties.
    order=sorted(vs,key=lambda v:sum((w,v) in r for w in vs))
    worlds=[(v,b) for v in order for b in bits[v]]
    def lt(x,y):
        return x!=y and x[1]<=y[1] and (x[0]==y[0] or (x[0],y[0]) in r)
    pred=[sum(1<<j for j,y in enumerate(worlds[:i]) if lt(y,x)) for i,x in enumerate(worlds)]
    def chi(mask):
        values={};total=0
        while mask:
            t=mask & -mask;mask-=t;i=t.bit_length()-1
            value=1-sum(v for j,v in values.items() if pred[i]>>j&1)
            values[i]=value;total+=value
        return total
    if chi((1<<len(worlds))-1)!=1:return False
    core=[('a',0),('f0',0),('f0_1_2',1),('y',1)]
    masks=[sum(1<<j for j,w in enumerate(worlds) if lt(w,c) or lt(c,w)) for c in core]
    for k in (2,3,4):
        for inds in combinations(range(4),k):
            if inds[-1]<2 or inds[0]>=2:continue
            mask=masks[inds[0]]
            for i in inds[1:]:mask &= masks[i]
            expected=0 if k==4 else 2 if inds==(0,3) else 1
            if chi(mask)!=expected:return False
    return True

def test(model):
    try:
        links.run('child',model)
        result=replay.replay(model)
    except ValueError as exc:
        if 'coarse contraction' in str(exc):return 'coarse beat check'
        raise
    except AssertionError as exc:
        # These candidates remain inconclusive rather than certified exclusions.
        return 'integral checker declined'
    return 'pass' if abs(result.get('multiplier',0))==2 else 'filtered checker declined'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--cap',type=int,default=2000);a=ap.parse_args()
    raw=json.loads((D/'inputs/endpoint-raw.json').read_text())
    bits=raw['allowed_bits'];vs=sorted(bits);r=closure(vs,raw['covers'])
    assert test(raw)=='pass' and euler_ok(vs,r,bits)
    nodes=[dict(model=raw,parent=None,merge=None)]
    cache={canonical(vs,r,bits):0};pending=[0];results=[];deadline=time.monotonic()+1200
    while pending and len(results)<a.cap:
        assert time.monotonic()<deadline
        idx=pending.pop()
        model=nodes[idx]['model'];vs=sorted(model['allowed_bits']);r=closure(vs,model['covers'])
        counts=Counter();edges=[]
        for a1,b in combinations([v for v in vs if len(bits[v])==2],2):
            child,s=quotient(vs,r,a1,b)
            if s is None:counts['additional collapse']+=1;continue
            if not euler_ok(child,s,bits):counts['Euler mismatch']+=1;continue
            key=canonical(child,s,bits)
            if key not in cache:
                new=dict(allowed_bits={v:bits[v] for v in child},covers=replay.covers(child,s))
                outcome=test(new)
                if outcome=='pass':
                    cache[key]=len(nodes);pending.append(len(nodes))
                    nodes.append(dict(parent=idx,merge=[a1,b],model=new))
                    if len(child)<min(len(n['model']['allowed_bits']) for n in nodes[:-1]):print('best',len(child),'node',len(nodes)-1,flush=True)
                else:cache[key]=outcome
            dest=cache[key]
            if isinstance(dest,int):edges.append([a1,b,dest]);counts['pass']+=1
            else:counts[dest]+=1
        results.append(dict(node=idx,counts=counts,edges=edges))
        if len(results)%50==0:print('expanded',len(results),'pending',len(pending),flush=True)
    out=dict(nodes=nodes,expansions=results,pending=pending,cap=a.cap)
    (D/'graph.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print('nodes',len(nodes),'pending',len(pending),'sizes',Counter(len(n['model']['allowed_bits']) for n in nodes),flush=True)
if __name__=='__main__':main()
