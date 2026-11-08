"""Exact finite checks; standard library; writes only iteration_02/checks.json."""
from itertools import combinations, product
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import json, time, hashlib

def closure(edges):
    edges=set(edges)
    while True:
        new=edges|{(a,d) for a,b in edges for c,d in edges if b==c}
        if new==edges:return edges
        edges=new

def cells(n,edges):
    return {k-1:[s for s in combinations(range(n),k) if all((s[i],s[i+1]) in edges for i in range(k-1))]
            for k in range(1,n+1)}

def relative(n,edges,labels):
    keep={e for e in edges if labels[e[0]] & ~labels[e[1]] == 0}
    k=cells(n,edges); l=cells(n,keep)
    rel={d:[s for s in k[d] if s not in set(l[d])] for d in k}
    matrices={}
    for d in range(1,n):
        rows={s:i for i,s in enumerate(rel[d-1])}
        matrix=[[0]*len(rel[d]) for _ in rows]
        for j,s in enumerate(rel[d]):
            for z in range(len(s)):
                face=s[:z]+s[z+1:]
                if face in rows:matrix[rows[face]][j]=(-1)**z
        matrices[d]=matrix
    return rel,matrices,keep

def f2rank(cols):
    piv={}
    for x in cols:
        while x:
            p=x.bit_length()-1
            if p in piv:x^=piv[p]
            else:piv[p]=x;break
    return len(piv)

def rational_rank(matrix):
    if not matrix:return 0
    a=[[Fraction(x) for x in row] for row in matrix]; r=0
    for j in range(len(a[0])):
        p=next((i for i in range(r,len(a)) if a[i][j]),None)
        if p is None:continue
        a[r],a[p]=a[p],a[r]; v=a[r][j]; a[r]=[x/v for x in a[r]]
        for i in range(r+1,len(a)):
            v=a[i][j]
            if v:a[i]=[x-v*y for x,y in zip(a[i],a[r])]
        r+=1
        if r==len(a):break
    return r

def determinant(matrix):
    a=[[Fraction(x) for x in row] for row in matrix]; answer=Fraction(1)
    for j in range(len(a)):
        p=next((i for i in range(j,len(a)) if a[i][j]),None)
        if p is None:return Fraction()
        if p!=j:a[j],a[p]=a[p],a[j];answer=-answer
        v=a[j][j];answer*=v
        for i in range(j+1,len(a)):
            v2=a[i][j]/v
            for k in range(j,len(a)):a[i][k]-=v2*a[j][k]
    return answer

def graph_data(r,columns):
    # Formal root is r. Its missing signs can always be chosen freely.
    adj=[[] for _ in range(r+1)]; signed=[[] for _ in range(r)]
    for j,col in enumerate(columns):
        assert 1<=len(col)<=2
        u=col[0][0];v=col[1][0] if len(col)==2 else r
        adj[u].append((v,j));adj[v].append((u,j))
        if len(col)==2:
            sigma=-col[0][1]*col[1][1]
            signed[u].append((v,sigma));signed[v].append((u,sigma))
    components=[];seen=set()
    for start in range(r+1):
        if start in seen:continue
        stack=[start];seen.add(start);nodes=[];es=set()
        while stack:
            u=stack.pop();nodes.append(u)
            for v,j in adj[u]:
                es.add(j)
                if v not in seen:seen.add(v);stack.append(v)
        components.append((nodes,es))
    forest=all(r in vs and len(es)==len(vs)-1 for vs,es in components)
    colors={};balanced=True
    for start in range(r):
        if start in colors:continue
        colors[start]=1;stack=[start]
        while stack:
            u=stack.pop()
            for v,sigma in signed[u]:
                val=sigma*colors[u]
                if v in colors:
                    if colors[v]!=val:balanced=False
                else:colors[v]=val;stack.append(v)
    return forest,balanced

def greedy(r,columns):
    rows=set(range(r)); cols=set(range(len(columns)));pairs=[]
    while rows:
        choices=[(i,[j for j in cols if any(v==i for v,s in columns[j])]) for i in sorted(rows)]
        choice=next(((i,js[0]) for i,js in choices if len(js)==1),None)
        if choice is None:break
        i,j=choice;rows.remove(i);cols.remove(j);pairs.append((i,j))
    return not rows and not cols,pairs

def enumerate_small():
    results=[]
    for n in range(1,6):
        edges_all=list(combinations(range(n),2)); counts=Counter()
        for mask in range(1<<len(edges_all)):
            edges={e for i,e in enumerate(edges_all) if mask>>i&1}
            if closure(edges)!=edges:continue
            triangles=[s for s in combinations(range(n),3) if (s[0],s[1]) in edges and (s[1],s[2]) in edges]
            if any(all((s[i],s[i+1]) in edges for i in range(3)) for s in combinations(range(n),4)):continue
            counts['posets']+=1
            for labels in product(range(4),repeat=n):
                counts['profiles']+=1
                deleted=sorted(e for e in edges if labels[e[0]] & ~labels[e[1]])
                index={e:i for i,e in enumerate(deleted)};columns=[]
                for a,b,c in triangles:
                    col=[(index[e],s) for e,s in (((a,b),1),((a,c),-1),((b,c),1)) if e in index]
                    if col:columns.append(col)
                if any(len(c)==3 for c in columns):continue
                counts['no_three_deleted_edges']+=1
                forest,balanced=graph_data(len(deleted),columns)
                counts['balanced']+=balanced
                neutral=len(deleted)==len(columns)==f2rank([sum(1<<i for i,s in c) for c in columns])
                collapsed,pairs=greedy(len(deleted),columns)
                assert neutral==forest==collapsed
                counts['neutral_and_collapsible']+=neutral
        results.append({'n':n,**counts});print(results[-1],flush=True)
    return results

def example(n,covers,labels):
    edges=closure(covers); rel,mats,keep=relative(n,edges,labels)
    b=mats.get(2,[]); ts=rel.get(2,[]); r=len(rel.get(1,[]))
    columns=[[(i,b[i][j]) for i in range(r) if b[i][j]] for j in range(len(ts))]
    no3=all(len(c)<=2 for c in columns)
    forest,balanced=graph_data(r,columns) if no3 else (False,False)
    collapse,pairs=greedy(r,columns)
    return {'n':n,'covers':list(covers),'labels_decimal':labels,'deleted_cells':rel,'boundaries':mats,
            'no_three':no3,'rooted_forest':forest,'row_switchable_to_ordinary_incidence':balanced,
            'edge_triangle_pruning_exhausts':collapse,'pruning_pairs_indices':pairs,
            'rank_d2_Q':rational_rank(b),'rank_d2_F2':f2rank([sum(1<<i for i,s in c) for c in columns])}

def main():
    start=time.perf_counter()
    local=Counter()
    for labels in product(range(4),repeat=3):
        pattern=tuple(name for name,(a,b) in zip(('xy','xz','yz'),((0,1),(0,2),(1,2))) if labels[a]&~labels[b])
        local[','.join(pattern) or 'none']+=1
    assert local=={'none':16,'xy':9,'yz':9,'xy,xz':11,'xz,yz':11,'xy,yz':2,'xy,xz,yz':6}
    enumeration=enumerate_small()
    positive=example(5,[(0,1),(0,2),(1,3),(1,4),(2,3),(2,4)],[0,2,1,2,1])
    assert positive['boundaries'][2]==[[1,0],[0,1]] and positive['edge_triangle_pruning_exhausts']
    # No single Boolean assignment can reproduce the simultaneous retained order.
    e=closure(positive['covers']);target={p for p in e if positive['labels_decimal'][p[0]]&~positive['labels_decimal'][p[1]]==0}
    matches=[b for b in product((0,1),repeat=5) if {p for p in e if b[p[0]]<=b[p[1]]}==target]
    assert not matches
    positive['one_bit_realizers']=matches
    fans=[]
    for r in range(1,6):
        for s in range(4):
            fan=example(2+r+s,[(0,1)]+[(1,j) for j in range(2,2+r+s)],[2,1]+[2]*r+[3]*s)
            assert fan['no_three'] and fan['row_switchable_to_ordinary_incidence']
            assert fan['rooted_forest']==(s==1)
            assert len(fan['deleted_cells'][1])-fan['rank_d2_Q']==(s==0)
            assert len(fan['deleted_cells'][2])-fan['rank_d2_Q']==max(s-1,0)
            fans.append({'r':r,'s':s,'relative_H1_rank':int(s==0),'relative_H2_rank':max(s-1,0),'collapses':s==1})
    fan=example(4,[(0,1),(1,2),(1,3)],[2,1,2,3])
    assert fan['boundaries'][2]==[[1,1],[1,0]]
    pc=closure(fan['covers']);first=[1,0,1,1];second=[0,1,0,1]
    rel1,b1,k1=relative(4,pc,first);rel2,b2,k2=relative(4,pc,second)
    rel21,b21,k21=relative(4,k2,first)
    assert b1[2]==[[1,1]] and len(rel1[2])-rational_rank(b1[2])==1
    assert b2[2]==[[1]] and b21[2]==[[1]]
    fan['coordinate1_first_relative_boundary']=b1[2]
    fan['coordinate2_first_relative_boundary']=b2[2]
    fan['coordinate1_after_coordinate2_relative_boundary']=b21[2]
    target_labels=[0,1,0,2]; queries=[first,second]
    def legal(s,q):
        rel,b,keep=relative(4,{(x,y) for x,y in pc if x in s and y in s},q)
        return len(rel[1])==len(rel[2])==rational_rank(b[2])
    @lru_cache(None)
    def correct(s,k):
        best=max(Counter(target_labels[x] for x in s).values())
        if k:
            for q in queries:
                children=[tuple(x for x in s if q[x]==v) for v in (0,1)]
                if all(children) and legal(s,q):best=max(best,sum(correct(ch,k-1) for ch in children))
        return best
    @lru_cache(None)
    def cost(s):
        if len({target_labels[x] for x in s})==1:return Fraction()
        candidates=[]
        for q in queries:
            children=[tuple(x for x in s if q[x]==v) for v in (0,1)]
            if all(children) and legal(s,q):candidates.append(1+sum(Fraction(len(ch),len(s))*cost(ch) for ch in children))
        assert candidates
        return min(candidates)
    fan['local_query_target']={'labels':target_labels,'uniform_prior':'1/4',
        'one_query_optimal_success':str(Fraction(correct(tuple(range(4)),1),4)),
        'two_query_optimal_success':str(Fraction(correct(tuple(range(4)),2),4)),
        'expected_exact_queries':str(cost(tuple(range(4))))}
    assert fan['local_query_target']['one_query_optimal_success']=='3/4'
    assert fan['local_query_target']['two_query_optimal_success']=='1'
    assert fan['local_query_target']['expected_exact_queries']=='3/2'
    v=example(3,[(0,1),(1,2)],[2,1,2]);assert v['boundaries'][2]==[[1],[1]]
    triple=example(3,[(0,1),(1,2)],[3,2,0]);assert triple['boundaries'][2]==[[1],[-1],[1]]
    covers=[(0,2),(0,3),(0,4),(1,2),(1,3),(1,4),(2,5),(3,6),(3,7),(4,5),(4,6),(4,7)]
    obstruction=example(8,covers,[1,2,3,2,0,0,2,1])
    assert obstruction['no_three'] and not obstruction['row_switchable_to_ordinary_incidence']
    rows=[(0,4),(0,5),(2,5),(1,5),(1,4),(1,7),(3,7),(0,3),(0,6)]
    triangles=[(0,4,5),(0,2,5),(1,2,5),(1,4,5),(1,4,7),(1,3,7),(0,3,7),(0,3,6),(0,4,6)]
    er=obstruction['deleted_cells'][1];tr=obstruction['deleted_cells'][2];b=obstruction['boundaries'][2]
    minor=[[b[er.index(e)][tr.index(t)] for t in triangles] for e in rows]
    assert determinant(minor)==2
    obstruction['unbalanced_cycle_minor']={'rows':rows,'columns':triangles,'matrix':minor,'determinant':'2'}
    assert len(er)==9 and len(tr)==11 and obstruction['rank_d2_Q']==obstruction['rank_d2_F2']==9
    high=example(4,[(0,1),(1,2),(2,3)],[0,1,0,0])
    assert high['boundaries'][2]==[[1,0,1],[0,1,-1]]
    assert high['boundaries'][3]==[[-1],[1],[1]]
    b=high['boundaries'][2];d=high['boundaries'][3]
    assert all(sum(b[i][j]*d[j][0] for j in range(3))==0 for i in range(2))
    assert rational_rank(d)==1
    high['relative_betti_Q']=[0,0,0,0]
    # Verify the full actual simplicial collapse, including the 3-cell first.
    es=closure([(0,1),(1,2),(2,3)]);ks=cells(4,es);remaining={s for ss in ks.values() for s in ss}
    pairs=[((1,2,3),(0,1,2,3)),((1,2),(0,1,2)),((1,3),(0,1,3))]
    for face,coface in pairs:
        assert {s for s in remaining if set(face)<set(s)}=={coface}
        remaining.remove(face);remaining.remove(coface)
    keep={p for p in es if [0,1,0,0][p[0]]<=[0,1,0,0][p[1]]}
    assert remaining=={s for ss in cells(4,keep).values() for s in ss}
    high['full_collapse_pairs']=pairs
    # Retained height-three branch attached to the positive example at vertex0.
    safe_high=example(8,positive['covers']+[(0,5),(5,6),(6,7)],[0,2,1,2,1,0,0,0])
    assert safe_high['deleted_cells'][3]==[] and safe_high['rooted_forest']
    output={'status':'all assertions passed','local_patterns_of_64':dict(local),'exhaustive_naturally_labelled_height_at_most_two':enumeration,
            'positive_two_bit_only_family_smallest_displayed':positive,'same_sign_triangle':v,'three_deleted_edges':triple,
            'main_fan_four_states':fan,'fan_parameter_checks':fans,
            'global_sign_obstruction':obstruction,'greater_height_failure':high,'greater_height_safe_extension':safe_high,
            'runtime_seconds':round(time.perf_counter()-start,4),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    target=Path(__file__).with_name('checks.json');target.write_text(json.dumps(output,indent=2),encoding='utf-8')
    print('PASS',target,'seconds',output['runtime_seconds'])

if __name__=='__main__':main()
