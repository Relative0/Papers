"""Replay by local biorthogonality cliques and compatibility graphs of lifted words."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product
from pathlib import Path
import json

D=Path(__file__).resolve().parent
X=tuple(range(7)); roles=(0,1,2)
T=list(permutations(X,3))
TID={t:i for i,t in enumerate(T)}
def read(f):
    return json.loads(f.read_text())
def bits(n):
    while n:
        low=n & -n
        yield low.bit_length()-1
        n-=low

def local_replay(data):
    kind=data['kind']
    m=[[int(x!=y)+int(x==0 and y==1)+int(kind==2 and x==1 and y==0) for y in range(6)] for x in range(6)]
    inv=data['scaled_inverse'];d=data['scale']
    assert all(sum(m[x][i]*inv[i][y] for i in range(6))==d*(x==y) for x in range(6) for y in range(6))
    @lru_cache(None)
    def cross(c,b):
        return sum(inv[x][y] for x in bits(c) for y in bits(b))
    boxes=[(b,c) for b in range(1,64) for c in range(1,64) if not b&c and cross(c,b)==d]
    arc=[0]*len(boxes)
    for i,(a,b) in enumerate(boxes):
        for j in range(i+1,len(boxes)):
            c,e=boxes[j]
            if cross(b,c)==0 and cross(e,a)==0:arc[i]|=1<<j
    options=set()
    def clique(cur,mask):
        if len(cur)==6:
            rect=[boxes[i] for i in cur]
            assert all(sum(bool(b & 1<<x) and bool(c & 1<<y) for b,c in rect)==m[x][y] for x in range(6) for y in range(6))
            options.add(tuple(sorted(''.join('0' if b & 1<<i else '1' if c & 1<<i else '2' for i in range(6)) for b,c in rect)))
            return
        while mask.bit_count()>=6-len(cur):
            bit=mask & -mask; mask-=bit; j=bit.bit_length()-1
            clique(cur+[j],mask&arc[j])
    clique([],(1<<len(boxes))-1)
    assert options==set(map(tuple,data['options']))
    return sorted(options),dict(vertices=len(boxes),edges=sum(m.bit_count() for m in arc),cliques=len(options))

def check_orbits(geo):
    geom=set(tuple(t) for t in geo['triangles'])
    perms=[p for p in permutations(X) if {tuple(sorted(p[x] for x in v)) for v in geom}==geom]
    def sgn(t):
        return sum(a>b for a,b in combinations(t,2))%2
    paired=[]
    for t in sorted(geom):
        variants=list(permutations(t))
        paired.append([tuple(sorted((e,o))) for e in variants for o in variants if sgn(e)==0 and sgn(o)==1])
    actual={tuple(sorted(u+v+w)) for u,v,w in product(*paired)}
    claimed=set()
    for profile in geo['profiles']:
        extras=[tuple(t) for t in profile['extras']]
        orbit={tuple(sorted(tuple(p[t[i]] for i in c) for t in extras)) for p in perms for c in permutations(roles)}
        assert len(orbit)==profile['mass'] and not (claimed&orbit)
        claimed |= orbit
    assert len(actual)==729 and claimed==actual

# Each exact coverage count is one field in a base-32 integer. The guard digit
# makes the 210 simultaneous comparisons independent under subtraction.
ones=sum(1<<(5*j) for j in range(210))
guard=16*ones
@lru_cache(None)
def row_score(w):
    return sum(1<<(5*j) for j,t in enumerate(T) if all(w[x]==c for c,x in enumerate(t)))

@lru_cache(None)
def domain(x, extra):
    role_groups=defaultdict(list)
    for t in extra:
        role_groups[t.index(x)].append(t)
    result=[]
    for i,group in role_groups.items():
        a,b=[h for h in roles if h!=i]
        u,v=group[0][a],group[0][b]
        if len(group)==2:assert (group[1][a],group[1][b])==(v,u)
        remain=sorted(set(X)-{x,u,v})
        coord=[u,v]+remain
        @lru_cache(None)
        def word(s):
            # Store a decoder word as a tuple indexed directly by final point.
            w=[i]*7
            for j,y in enumerate(coord):w[y]=(a,b,i)[int(s[j])]
            return tuple(w)
        for template in OPTIONS[len(group)]:
            ws=frozenset(word(s) for s in template)
            result.append((i,ws,sum(row_score(w) for w in ws)))
    return result

def check_profile(geo,extras):
    add=sum(1<<(5*TID[t]) for t in extras)
    budget=ones+add
    def fits(sc): return (guard+budget-sc)&guard==guard
    xlist=[x for x in X if sum(x in t for t in geo)==1]
    domains={x:domain(x,tuple(t for t in extras if x in t)) for x in xlist}
    domains={x:[z for z in dom if fits(z[2])] for x,dom in domains.items()}
    # Small unsatisfiable subsets are stagewise certificates. Each graph vertex
    # denotes one exact leaf slice. Edges enforce both row identity and 210 cell caps.
    @lru_cache(None)
    def links(x,y):
        dx,dy=domains[x],domains[y]
        table=[0]*len(dx)
        for a in {i for i,_,_ in dx}:
            left=[(j,w,sc) for j,(i,w,sc) in enumerate(dx) if a==i]
            for b in {i for i,_,_ in dy}:
                signatures=defaultdict(list)
                for k,(i,w,sc) in enumerate(dy):
                    if i==b:
                        signatures[frozenset(v for v in w if v[x]==a)].append((k,sc))
                for j,w,sc in left:
                    common=frozenset(v for v in w if v[y]==b)
                    matches=signatures.get(common,())
                    if matches:
                        count=sc-sum(row_score(v) for v in common)
                        for k,other in matches:
                            if fits(count+other):table[j] |= 1<<k
        return tuple(table)
    # Try every pair and three-leaf subset, choosing a short refutation if possible.
    # First use pair capacity/row identities alone, then confirm the full union.
    def visit(sub):
        count=0; examined=0
        def go(left,ws,sc):
            nonlocal count,examined
            if not left:
                count+=1;return
            x,allowed=left[0]
            for j in bits(allowed):
                examined+=1
                _,new,total=domains[x][j]
                u=ws|new
                if len(u)>20:continue
                exact=sc+total-sum(row_score(w) for w in ws&new)
                if not fits(exact):continue
                tail=[(y,mask&links(x,y)[j]) for y,mask in left[1:]]
                if all(mask for _,mask in tail):
                    go(tail,u,exact)
        go([(x,(1<<len(domains[x]))-1) for x in sub],frozenset(),0)
        return count,examined
    # Discover an obstruction through short prefixes, then delete unnecessary leaves.
    core=list(xlist)
    def impossible(ss):return visit(ss)[0]==0
    assert impossible(core)
    for x in reversed(xlist):
        sub=[y for y in core if y!=x]
        if impossible(sub):core=sub
    n,examined=visit(core)
    assert n==0
    controls=[visit([y for y in core if y!=x])[0] for x in core]
    assert all(controls)
    return dict(core=core,count=n,search_visits=examined,single_deletion_positive_counts=controls)

def positive():
    file=D.parent/'recoverable-memory-s7-c360b3cc'/'verified.json'
    code=[[int(v) for v in w] for w in read(file)['rows']]
    def usable(w,t):return all(w[x]==c for c,x in enumerate(t))
    lookup={t:[j for j,w in enumerate(code) if usable(w,t)] for t in T}
    assert len(code)==21 and all(lookup.values())
    histories=sum(code[lookup[p[:3]][0]][p[i]]==i for p in permutations(X) for i in roles)
    deletions=[sum(js==[j] for js in lookup.values()) for j in range(len(code))]
    assert histories==15120 and deletions==[8]*21
    return dict(targets=len(lookup),histories=histories,single_deletion_missing=deletions)

if __name__=='__main__':
    OPTIONS={};local={}
    for data in read(D/'templates.json'):
        opts,stats=local_replay(data)
        OPTIONS[data['kind']]=opts;local[data['kind']]=stats
    out=dict(local_cliques=local,area216=[],control=positive())
    for i,g in enumerate(read(D/'designs.json')['geometries']):
        check_orbits(g)
        block=[check_profile(g['triangles'],[tuple(t) for t in p['extras']]) for p in g['profiles']]
        out['area216'].append(block)
        (D/'independent.json').write_text(json.dumps(out,indent=1))
        print('geometry',i,'minimal certificates by size',dict(Counter(len(r['core']) for r in block)),flush=True)

