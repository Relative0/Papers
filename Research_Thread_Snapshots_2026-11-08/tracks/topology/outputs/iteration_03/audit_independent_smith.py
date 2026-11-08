"""Independent reconstruction from covers/labels, exact integral certificates.
No imports of the discovery or previous-iteration verification code.
"""
from itertools import combinations
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs'/'iteration_03'

def eye(n):return [[int(i==j) for j in range(n)] for i in range(n)]
def mul(a,b):return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]
def determinant(a):
 a=[[Fraction(x) for x in row] for row in a];d=Fraction(1)
 for j in range(len(a)):
  i=next((i for i in range(j,len(a)) if a[i][j]),None)
  if i is None:return Fraction()
  if i!=j:a[i],a[j]=a[j],a[i];d=-d
  p=a[j][j];d*=p
  for i in range(j+1,len(a)):
   q=a[i][j]/p
   for k in range(j,len(a)):a[i][k]-=q*a[j][k]
 return d

def unit_smith(b):
 n=len(b);a=[row[:] for row in b];u=eye(n);v=eye(n);ops=[]
 for k in range(n):
  pivot=next(((i,j) for i in range(k,n) for j in range(k,n) if abs(a[i][j])==1),None)
  if pivot is None:break
  i,j=pivot
  if i!=k:
   a[i],a[k]=a[k],a[i];u[i],u[k]=u[k],u[i];ops.append(['swap_rows',i,k])
  if j!=k:
   for m in (a,v):
    for row in m:row[j],row[k]=row[k],row[j]
   ops.append(['swap_columns',j,k])
  if a[k][k]<0:
   a[k]=[-x for x in a[k]];u[k]=[-x for x in u[k]];ops.append(['negate_row',k])
  for i in range(n):
   if i!=k and a[i][k]:
    q=a[i][k]
    a[i]=[x-q*y for x,y in zip(a[i],a[k])]
    u[i]=[x-q*y for x,y in zip(u[i],u[k])]
    ops.append(['add_row_multiple',i,k,-q])
  for j in range(n):
   if j!=k and a[k][j]:
    q=a[k][j]
    for m in (a,v):
     for row in m:row[j]-=q*row[k]
    ops.append(['add_column_multiple',j,k,-q])
 for i in range(n):
  if a[i][i]<0:
   a[i]=[-x for x in a[i]];u[i]=[-x for x in u[i]];ops.append(['negate_row',i])
 assert all(a[i][j]==0 for i in range(n) for j in range(n) if i!=j)
 assert mul(mul(u,b),v)==a
 assert abs(determinant(u))==abs(determinant(v))==1
 return {'D':a,'U':u,'V':v,'elementary_operations':ops,'det_U':str(determinant(u)),'det_V':str(determinant(v))}

def boundary(t):return {t[:i]+t[i+1:]:(-1)**i for i in range(len(t))}

def inspect(name,n,covers,labels):
 edges=set(covers)
 while True:
  enlarged=edges|{(a,d) for a,b in edges for c,d in edges if b==c}
  if edges==enlarged:break
  edges=enlarged
 assert not any(all((s[i],s[i+1]) in edges for i in range(3)) for s in combinations(range(n),4))
 triangles=[s for s in combinations(range(n),3) if all(e in edges for e in combinations(s,2))]
 retained={e for e in edges if not labels[e[0]] & ~labels[e[1]]}
 ltri=[s for s in triangles if all(e in retained for e in combinations(s,2))]
 er=sorted(edges-retained);tr=[s for s in triangles if s not in ltri]
 b=[[boundary(t).get(e,0) for t in tr] for e in er]
 counts=[sum(x!=0 for x in col) for col in zip(*b)]
 assert set(counts)=={2}
 assert len(er)==len(tr)
 smith=unit_smith(b)
 assert [smith['D'][i][i] for i in range(len(er))]==[1]*(len(er)-1)+[2]

 # Actual relative graph: each edge row and triangle column has degree two.
 assert all(sum(x!=0 for x in row)==2 for row in b)
 adj=defaultdict(list)
 for j,col in enumerate(zip(*b)):
  nz=[i for i,x in enumerate(col) if x]
  p,q=nz;sgn=-col[p]*col[q]
  adj[p].append((q,j,sgn));adj[q].append((p,j,sgn))
 row_cycle=[0];col_cycle=[];sign=1;prev=None;cur=0
 while True:
  nxt,j,sgn=next(x for x in adj[cur] if x[0]!=prev)
  col_cycle.append(j);sign*=sgn
  if nxt==0:break
  row_cycle.append(nxt);prev,cur=cur,nxt
 assert len(set(row_cycle))==len(er) and sign==-1

 # Topological interpretation: connected vertex links must be paths or cycles.
 links={};boundary_edges=[]
 for e in sorted(edges):
  degree=sum(set(e)<=set(t) for t in triangles)
  assert degree in (1,2)
  if degree==1:boundary_edges.append(e)
 for x in range(n):
  le=[tuple(y for y in t if y!=x) for t in triangles if x in t]
  ladj=defaultdict(list)
  for a,c in le:ladj[a].append(c);ladj[c].append(a)
  seen=set();stack=[next(iter(ladj))]
  while stack:
   q=stack.pop()
   if q in seen:continue
   seen.add(q);stack.extend(ladj[q])
  assert seen==set(ladj)
  deg=[len(ladj[v]) for v in ladj]
  assert (all(d==2 for d in deg)) or (deg.count(1)==2 and all(d in (1,2) for d in deg))
  links[x]={'edges':le,'type':'cycle' if all(d==2 for d in deg) else 'path'}
 badj=defaultdict(list)
 for a,c in boundary_edges:badj[a].append(c);badj[c].append(a)
 assert all(len(v)==2 for v in badj.values())
 start=min(badj);walk=[start];previous=None;cur=start
 while True:
  nxt=min(v for v in badj[cur] if v!=previous)
  if nxt==start:break
  walk.append(nxt);previous,cur=cur,nxt
 assert len(walk)==len(badj)
 walk.append(start)
 boundary_chain={tuple(sorted((a,c))):1 if a<c else -1 for a,c in zip(walk,walk[1:])}

 # Independently collapse every K triangle to a connected graph, retaining vertices.
 es=set(edges);ts=set(triangles);collapses=[]
 while ts:
  choice=next(((e,incident[0]) for e in sorted(es)
               if len(incident:=[t for t in ts if set(e)<=set(t)])==1),None)
  assert choice is not None
  e,t=choice;es.remove(e);ts.remove(t);collapses.append((e,t))
 assert len(es)==n
 par=list(range(n))
 def find(x):
  while par[x]!=x:x=par[x]
  return x
 tree=[];chords=[]
 for a,c in sorted(es):
  u,w=find(a),find(c)
  if u==w:chords.append((a,c))
  else:par[u]=w;tree.append((a,c))
 assert len(tree)==n-1 and len(chords)==1
 # Primitive integral cocycle on surviving unicyclic graph, extended backward.
 eta={e:int(e==chords[0]) for e in es}
 for e,t in reversed(collapses):
  bd=boundary(t);eta[e]=-bd[e]*sum(s*eta[f] for f,s in bd.items() if f!=e)
 assert all(sum(s*eta[e] for e,s in boundary(t).items())==0 for t in triangles)
 evaluation=sum(q*eta[e] for e,q in boundary_chain.items())
 assert abs(evaluation)==2

 # L collapses onto the actual boundary: remove its triangular flap and vertex.
 lfaces={s for size in (1,2,3) for s in combinations(range(n),size)
         if (size==1 or size==2 and s in retained or size==3 and s in ltri)}
 target={(x,) for x in badj}|set(boundary_edges)
 lpairs=[]
 while lfaces!=target:
  choice=None
  for face in sorted(lfaces-target,key=lambda s:(-len(s),s)):
   above=[s for s in lfaces if set(face)<set(s)]
   if len(above)==1 and len(above[0])==len(face)+1 and above[0] not in target:
    choice=face,above[0];break
  assert choice
  f,c=choice;lfaces.remove(f);lfaces.remove(c);lpairs.append(choice)
 result={'name':name,'n':n,'input_covers':covers,'labels_decimal':labels,
  'all_edges':sorted(edges),'all_triangles':triangles,'retained_edges':sorted(retained),'retained_triangles':ltri,
  'K_fvector':[n,len(edges),len(triangles)],'L_fvector':[n,len(retained),len(ltri)],
  'deleted_edges':er,'deleted_triangles':tr,'relative_d2':b,'relative_det':str(determinant(b)),
  'smith_certificate':smith,'signed_cycle':{'rows':[er[i] for i in row_cycle],'columns':[tr[j] for j in col_cycle],'sign_product':sign},
  'vertex_links':links,'boundary_cycle':walk,'K_edge_triangle_collapse_sequence':collapses,
  'remaining_graph_edges':sorted(es),'graph_spanning_tree':tree,'graph_chord':chords[0],
  'integral_primitive_cocycle':[[*e,eta[e]] for e in sorted(eta)],'boundary_evaluation':evaluation,
  'L_to_boundary_collapse_sequence':lpairs,
  'homology_Z':{'K':{'H0':'Z','H1':'Z','H2':'0'},'L':{'H0':'Z','H1':'Z','H2':'0'},
                'pair':{'H0':'0','H1':'Z/2','H2':'0'},'inclusion_H1':f'multiplication by {evaluation} in the specified bases'},
  'interpretation':'K compact connected surface, one boundary circle, Euler characteristic0; Mobius strip. L boundary circle plus one triangular flap.',
  'status':'all assertions passed'}
 return result

nine=inspect('final_nine_state',9,[(0,2),(0,3),(0,5),(1,3),(1,4),(1,5),(2,6),(2,7),(3,7),(4,7),(4,8),(5,6),(5,8)],[1,2,0,3,0,1,2,0,1])
eleven=inspect('earlier_eleven_state',11,[(0,3),(0,7),(1,5),(1,6),(1,7),(2,3),(2,4),(2,5),(3,8),(4,8),(4,9),(5,9),(6,9),(6,10),(7,8),(7,10)],[1,2,3,3,0,3,0,1,2,0,1])
for r in (nine,eleven):
 (OUT/('audit_'+r['name']+'.json')).write_text(json.dumps(r,indent=2),encoding='utf-8')
 print(r['name'],r['status'],'f',r['K_fvector'],r['L_fvector'],'det',r['relative_det'],'inclusion',r['boundary_evaluation'])
 print('boundary',r['boundary_cycle'],'Lcollapse',r['L_to_boundary_collapse_sequence'])
 print('Kcollapse',r['K_edge_triangle_collapse_sequence'])
 print('cochain nonzero',[row for row in r['integral_primitive_cocycle'] if row[-1]])
