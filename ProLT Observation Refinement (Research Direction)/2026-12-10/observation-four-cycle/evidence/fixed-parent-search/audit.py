"""Audit the full quotient graph independently of its closure and Euler screening code."""
import json,time
from collections import Counter
from itertools import combinations
from pathlib import Path
D=Path(__file__).resolve().parent
CORE=['a','f0','f0_1_2','y']
def relation(raw):
    vs=sorted(raw['allowed_bits']);after={v:[] for v in vs}
    for u,v in raw['covers']:after[u].append(v)
    result=set()
    for u in vs:
        stack=list(after[u])
        while stack:
            v=stack.pop()
            if (u,v) in result:continue
            result.add((u,v));stack.extend(after[v])
    return vs,result

def merged(vs,r,a,b):
    if any((a,v) in r and (v,b) in r or (b,v) in r and (v,a) in r for v in vs):return None
    rest=[v for v in vs if v!=b]
    # In the quotient a path using the identified point is a path into
    # either preimage followed by a path out of either preimage.
    before={a}|{u for u,v in r if v in (a,b) and u!=b}
    after={a}|{v for u,v in r if u in (a,b) and v!=b}
    return rest,{e for e in r if b not in e}|{(u,v) for u in before for v in after if u!=v}

def iso(vs,r,ws,s):
    def signature(v,g):return (v if v in CORE else '',sum(y==v for x,y in g),sum(x==v for x,y in g))
    domains={v:[w for w in ws if signature(v,r)==signature(w,s)] for v in vs}
    seq=sorted(vs,key=lambda v:len(domains[v]))
    mapping={};used=set()
    def extend(i):
        if i==len(seq):return True
        v=seq[i]
        for w in domains[v]:
            if w in used:continue
            if any(((v,x) in r)!=((w,y) in s) or ((x,v) in r)!=((y,w) in s) for x,y in mapping.items()):continue
            mapping[v]=w;used.add(w)
            if extend(i+1):return True
            del mapping[v];used.remove(w)
        return False
    return extend(0)

def worlds(vs,r,bits):
    # Reverse topological order for counting chains by their first vertex.
    vs=sorted(vs,key=lambda v:sum(x==v for x,y in r))
    return [(v,b) for v in vs for b in reversed(bits[v])]
def lt(u,v,r):return u!=v and u[1]<=v[1] and (u[0]==v[0] or (u[0],v[0]) in r)
def euler(vs,r):
    totals=[]
    for i,u in enumerate(vs):totals.append(1-sum(totals[j] for j in range(i) if lt(u,vs[j],r)))
    return sum(totals)
def mismatch(vs,r,bits):
    ws=worlds(vs,r,bits)
    if euler(ws,r)!=1:return True
    core=[(v,int(i>=2)) for i,v in enumerate(CORE)]
    for k in (4,2,3):
        for c in combinations(core,k):
            if c[0][1]==c[-1][1]:continue
            link=[w for w in ws if all(lt(w,u,r) or lt(u,w,r) for u in c)]
            if euler(link,r)!=(0 if k==4 else 2 if c==(core[0],core[-1]) else 1):return True
    return False

def mod2(vs,r,bits):
    ws=worlds(vs,r,bits);cells=[()];indices=[()];ranks=[0];sizes=[1]
    nexts={w:[v for v in ws if lt(w,v,r)] for w in ws}
    while cells:
        ids={s:i for i,s in enumerate(cells)}
        cells=[(w,) for w in ws] if cells==[()] else [c+(w,) for c in cells for w in nexts[c[-1]]]
        pivots={}
        for c in cells:
            col=sum(1<<ids[c[:i]+c[i+1:]] for i in range(len(c)))
            while col and col.bit_length() in pivots:col ^= pivots[col.bit_length()]
            if col:pivots[col.bit_length()]=col
        ranks.append(len(pivots));sizes.append(len(cells))
    return {str(i-1):v-ranks[i]-ranks[i+1] for i,v in enumerate(sizes[:-1]) if v!=ranks[i]+ranks[i+1]}

def main():
    g=json.loads((D/'graph.json').read_text());nodes=g['nodes'];rels=[relation(n['model']) for n in nodes]
    assert not g['pending'] and sorted(x['node'] for x in g['expansions'])==list(range(len(nodes)))
    bits=nodes[0]['model']['allowed_bits'];total=Counter();paths=Counter({0:1});byparent={}
    deadline=time.monotonic()+600
    for row in g['expansions']:
        assert time.monotonic()<deadline
        idx=row['node'];vs,r=rels[idx];counts=Counter()
        edges={(a,b):dst for a,b,dst in row['edges']};assert len(edges)==len(row['edges'])
        for a,b in combinations([v for v in vs if len(bits[v])==2],2):
            candidate=merged(vs,r,a,b)
            if candidate is None:s='additional collapse'
            elif (a,b) in edges:
                assert iso(*candidate,*rels[edges[a,b]])
                s='pass'
            else:
                assert mismatch(*candidate,bits)
                s='Euler mismatch'
            counts[s]+=1
        assert counts==Counter(row['counts']);byparent[idx]=list(edges.values());total+=counts
    for idx in sorted(byparent,key=lambda idx:-len(rels[idx][0])):
        for dest in byparent[idx]:paths[dest]+=paths[idx]
    smallest=min(len(v) for v,r in rels)
    ids=[i for i,(v,r) in enumerate(rels) if len(v)==smallest]
    endpoint_counts={i:paths[i] for i in ids}
    (D/'graph-audit.json').write_text(json.dumps(dict(verified_operations=total,paths_to_smallest=endpoint_counts),indent=1)+'\n')
    print(total,endpoint_counts)
if __name__=='__main__':main()
