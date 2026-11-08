"""Independent reconstruction and integer certificates for the nine-state witness.
Standard library only. Run directly; writes adjacent checks.json only.
"""
from pathlib import Path
from itertools import combinations
from fractions import Fraction
from collections import defaultdict
import json,hashlib,time

COVERS=[(0,2),(0,3),(0,5),(1,3),(1,4),(1,5),(2,6),(2,7),(3,7),(4,7),(4,8),(5,6),(5,8)]
LABELS=[1,2,0,3,0,1,2,0,1]

def closure(edges):
    edges=set(edges)
    while True:
        new=edges|{(a,d) for a,b in edges for c,d in edges if b==c}
        if new==edges:return edges
        edges=new

def complex_of(edges):
    cells={}
    for d in range(9):
        cc=[c for c in combinations(range(9),d+1) if all((c[i],c[i+1]) in edges for i in range(d))]
        if cc:cells[d]=cc
    return cells

def boundary(c):return {c[:i]+c[i+1:]:(-1)**i for i in range(len(c))} if len(c)>1 else {}

def matrix(rows,cols):
    ix={r:i for i,r in enumerate(rows)};a=[[0]*len(cols) for _ in rows]
    for j,c in enumerate(cols):
        for r,v in boundary(c).items():
            if r in ix:a[ix[r]][j]=v
    return a

def eye(n):return [[int(i==j) for j in range(n)] for i in range(n)]
def mm(a,b):return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]

def det(a):
    a=[[Fraction(v) for v in row] for row in a];d=Fraction(1)
    for j in range(len(a)):
        p=next((i for i in range(j,len(a)) if a[i][j]),None)
        if p is None:return Fraction()
        if p!=j:a[p],a[j]=a[j],a[p];d=-d
        value=a[j][j];d*=value
        for i in range(j+1,len(a)):
            f=a[i][j]/value
            for k in range(j,len(a)):a[i][k]-=f*a[j][k]
    return d

def smith_unit_certificate(b):
    """Unimodular unit elimination; final block here is scalar 2."""
    n=len(b);a=[row[:] for row in b];u=eye(n);v=eye(n);ops=[]
    for k in range(n):
        pivot=next(((i,j) for i in range(k,n) for j in range(k,n) if abs(a[i][j])==1),None)
        if pivot is None:break
        i,j=pivot
        if i!=k:
            a[i],a[k]=a[k],a[i];u[i],u[k]=u[k],u[i];ops.append(['swap_rows',i,k])
        if j!=k:
            for row in a:row[j],row[k]=row[k],row[j]
            for row in v:row[j],row[k]=row[k],row[j]
            ops.append(['swap_columns',j,k])
        if a[k][k]==-1:
            a[k]=[-x for x in a[k]];u[k]=[-x for x in u[k]];ops.append(['negate_row',k])
        for i in range(n):
            if i==k or a[i][k]==0:continue
            f=a[i][k];a[i]=[x-f*y for x,y in zip(a[i],a[k])];u[i]=[x-f*y for x,y in zip(u[i],u[k])]
            ops.append(['row_subtract_multiple',i,k,f])
        for j in range(n):
            if j==k or a[k][j]==0:continue
            f=a[k][j]
            for i in range(n):a[i][j]-=f*a[i][k];v[i][j]-=f*v[i][k]
            ops.append(['column_subtract_multiple',j,k,f])
    if a[-1][-1]<0:
        a[-1]=[-x for x in a[-1]];u[-1]=[-x for x in u[-1]];ops.append(['negate_row',n-1])
    assert mm(mm(u,b),v)==a
    assert abs(det(u))==abs(det(v))==1
    assert all(a[i][j]==(1 if i<8 else 2) if i==j else a[i][j]==0 for i in range(n) for j in range(n))
    return {'U':u,'V':v,'D':a,'operations':ops,'det_U':str(det(u)),'det_V':str(det(v))}

def rank_mod(a,p):
    a=[[x%p for x in row] for row in a];r=0
    for j in range(len(a[0])):
        q=next((i for i in range(r,len(a)) if a[i][j]),None)
        if q is None:continue
        a[q],a[r]=a[r],a[q];inv=pow(a[r][j],-1,p);a[r]=[x*inv%p for x in a[r]]
        for i in range(r+1,len(a)):
            f=a[i][j]
            a[i]=[(x-f*y)%p for x,y in zip(a[i],a[r])]
        r+=1
        if r==len(a):break
    return r

def connected(vertices,edges):
    adj=defaultdict(set)
    for x,y in edges:adj[x].add(y);adj[y].add(x)
    seen={next(iter(vertices))};stack=list(seen)
    while stack:
        for v in adj[stack.pop()]-seen:seen.add(v);stack.append(v)
    return seen==set(vertices)

def collapse_to_graph(cells):
    edges=set(cells[1]);triangles=set(cells.get(2,[]));trace=[]
    expr={e:{e:1} for e in edges}
    while triangles:
        incident={e:[t for t in triangles if set(e)<set(t)] for e in edges}
        free=next((e for e in sorted(edges) if len(incident[e])==1),None)
        assert free is not None
        t=incident[free][0];bd=boundary(t);coeff=bd[free]
        replacement={e:-value//coeff for e,value in bd.items() if e!=free}
        for z in expr.values():
            f=z.pop(free,0)
            if f:
                for e,value in replacement.items():
                    z[e]=z.get(e,0)+f*value
                    if not z[e]:del z[e]
        trace.append([free,t]);edges.remove(free);triangles.remove(t)
    assert connected(range(9),edges)
    assert len(edges)==9
    return {'collapse_pairs':trace,'final_edges':sorted(edges),'integral_homology':['Z','Z','0']},expr

def main():
    start=time.perf_counter();edges=closure(COVERS)
    # Alternate Boolean test implements product order directly, rather than bit masks.
    bits=[((x>>1)&1,x&1) for x in LABELS]
    kept={e for e in edges if all(a<=b for a,b in zip(bits[e[0]],bits[e[1]]))}
    k=complex_of(edges);l=complex_of(kept)
    assert max(k)==2
    assert [len(k[d]) for d in range(3)]==[9,19,10]
    assert [len(l[d]) for d in range(3)]==[9,10,1]
    er=sorted(edges-kept);tr=sorted(set(k[2])-set(l[2]));b=matrix(er,tr)
    assert len(er)==len(tr)==9
    assert all(sum(b[i][j]!=0 for i in range(9))==2 for j in range(9))
    assert all(sum(x!=0 for x in row)==2 for row in b)
    assert det(b)==2
    certificate=smith_unit_certificate(b)
    cycle_rows=[(0,6),(0,2),(0,7),(3,7),(1,7),(1,4),(1,8),(1,5),(5,6)]
    cycle_cols=[(0,2,6),(0,2,7),(0,3,7),(1,3,7),(1,4,7),(1,4,8),(1,5,8),(1,5,6),(0,5,6)]
    cycle_signs=[]
    for j,t in enumerate(cycle_cols):
        e,f=cycle_rows[j],cycle_rows[(j+1)%9];col=tr.index(t)
        assert {er[i] for i in range(9) if b[i][col]}=={e,f}
        cycle_signs.append(-b[er.index(e)][col]*b[er.index(f)][col])
    assert cycle_signs==[1,1,1,1,1,1,1,-1,1]
    ck,expr=collapse_to_graph(k);cl,_=collapse_to_graph(l)
    # Boundary of the actual triangulated complex, distinct from relative boundary.
    bedges=[e for e in k[1] if sum(set(e)<set(t) for t in k[2])==1]
    boundary_cycle=[0,3,1,6,2,7,4,8,0]
    z={tuple(sorted((x,y))):(1 if x<y else -1) for x,y in zip(boundary_cycle,boundary_cycle[1:])}
    assert set(z)==set(bedges) and len(bedges)==8
    # Verify all vertex links are a path or a circle; sole interior vertex is5.
    links={}
    for x in range(9):
        vs={y for e in k[1] if x in e for y in e if y!=x}
        es=[tuple(y for y in t if y!=x) for t in k[2] if x in t]
        degrees={y:sum(y in e for e in es) for y in vs}
        assert connected(vs,es)
        is_circle=all(d==2 for d in degrees.values())
        assert is_circle==(x==5)
        if not is_circle:assert sorted(degrees.values())==[1,1]+[2]*(len(vs)-2)
        links[x]={'vertices':sorted(vs),'edges':es,'type':'circle' if is_circle else 'path'}
    assert set(l[1])==set(bedges)|{(0,5),(5,8)} and l[2]==[(0,5,8)]
    # Primitive graph cocycle: choose the one edge outside a spanning tree.
    parent=list(range(9))
    def find(x):
        while parent[x]!=x:x=parent[x]
        return x
    chord=None
    for x,y in ck['final_edges']:
        a,c=find(x),find(y)
        if a==c:assert chord is None;chord=(x,y)
        else:parent[a]=c
    phi={e:expr[e].get(chord,0) for e in k[1]}
    assert all(sum(value*phi[e] for e,value in boundary(t).items())==0 for t in k[2])
    degree=sum(value*phi[e] for e,value in z.items())
    assert abs(degree)==2
    abs_matrices={'K_d1':matrix(k[0],k[1]),'K_d2':matrix(k[1],k[2]),
                  'L_d1':matrix(l[0],l[1]),'L_d2':matrix(l[1],l[2])}
    assert all(x==0 for row in mm(abs_matrices['K_d1'],abs_matrices['K_d2']) for x in row)
    assert all(x==0 for row in mm(abs_matrices['L_d1'],abs_matrices['L_d2']) for x in row)
    ranks={str(p):rank_mod(b,p) for p in (2,3,5,7,11)}
    assert ranks=={'2':8,'3':9,'5':9,'7':9,'11':9}
    one_bit=[]
    for coordinate in range(2):
        kept1={e for e in edges if bits[e[0]][coordinate]<=bits[e[1]][coordinate]}
        l1=complex_of(kept1)
        e1=sorted(edges-kept1);t1=sorted(set(k[2])-set(l1[2]));b1=matrix(e1,t1)
        assert len(e1)==5 and len(t1)==6
        # A full-row minor of determinant +/-1 certifies surjectivity over Z.
        minor_columns=next(jj for jj in combinations(range(6),5)
                           if abs(det([[row[j] for j in jj] for row in b1]))==1)
        one_bit.append({'coordinate':coordinate,'deleted_edges':e1,'deleted_triangles':t1,
            'relative_boundary':b1,'unit_minor_columns':minor_columns,
            'unit_minor_determinant':str(det([[row[j] for j in minor_columns] for row in b1])),
            'homology_Z':{'H0':'0','H1':'0','H2':'Z'},'RF_legal_initially':False})
    result={'status':'all assertions passed','n':9,'levels':[[0,1],[2,3,4,5],[6,7,8]],
        'covers':COVERS,'labels_bits':bits,'labels_decimal':LABELS,'all_comparabilities':sorted(edges),'retained_comparabilities':sorted(kept),
        'K_cells':k,'L_cells':l,'relative_edges':er,'relative_triangles':tr,'relative_boundary_B':b,'determinant':'2',
        'smith_diagonal':[1]*8+[2],'smith_certificate':certificate,
        'signed_cycle':{'rows':cycle_rows,'columns':cycle_cols,'signs':cycle_signs,'root_columns':[]},
        'relative_homology_Z':{'H0':'0','H1':'Z/2','H2':'0','higher':'0'},
        'relative_homology_F2':{'H0':0,'H1':1,'H2':1,'higher':0},
        'relative_homology_characteristic_not_2':'zero in every degree; determinant2 is invertible',
        'ranks_over_checked_prime_fields':ranks,'absolute_chain_matrices':abs_matrices,
        'individual_bit_checks':one_bit,
        'K_collapse_to_circle_type_graph':ck,'L_collapse_to_circle_type_graph':cl,
        'surface_certificate':{'vertex_links':links,'boundary_cycle':boundary_cycle,'Euler_characteristic':0,'boundary_components':1,
           'conclusion':'compact connected surface with one boundary and chi0, hence Mobius strip'},
        'inclusion_certificate':{'primitive_cocycle_chord':chord,'cocycle_coefficients_K_edge_order':[phi[e] for e in k[1]],
           'boundary_cycle_pairing':degree,'H1_inclusion':'multiplication by2 after choosing generator signs'},
        'runtime_seconds':round(time.perf_counter()-start,6),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    out=Path(__file__).with_name('checks.json');out.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({key:result[key] for key in ('status','determinant','smith_diagonal','ranks_over_checked_prime_fields','runtime_seconds')},indent=2))
    print('inclusion degree',degree,'output',out)

if __name__=='__main__':main()
