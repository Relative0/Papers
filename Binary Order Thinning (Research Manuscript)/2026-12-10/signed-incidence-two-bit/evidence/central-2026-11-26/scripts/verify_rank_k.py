"""Independent standard-library validation of k-copy chain certificates."""
from pathlib import Path
import json,itertools,hashlib
D=Path(__file__).resolve().parents[1]
def multiply(A,B):
 C=[[0]*len(B[0])for _ in A]
 for i,row in enumerate(A):
  for k,a in enumerate(row):
   if a:
    for j,b in enumerate(B[k]):
     if b:C[i][j]+=a*b
 return C
def det(A):
 A=[r[:]for r in A];n=len(A);sign=1;prev=1
 for k in range(n-1):
  r=next(i for i in range(k,n)if A[i][k])
  if r!=k:A[k],A[r]=A[r],A[k];sign=-sign
  pivot=A[k][k]
  for i in range(k+1,n):
   for j in range(k+1,n):
    num=A[i][j]*pivot-A[i][k]*A[k][j];assert num%prev==0;A[i][j]=num//prev
  for i in range(k+1,n):A[i][k]=0
  prev=pivot
 return sign*A[-1][-1]
checks=[]
for k in range(1,7):
 path=D/'results'/f'gluing-k{k}.json';w=json.loads(path.read_text());vs=w['vertices'];idx={v:i for i,v in enumerate(vs)};N=len(vs)
 reach=[[False]*N for _ in vs]
 for x,y in w['covers']:reach[idx[x]][idx[y]]=True
 for t in range(N):
  for i in range(N):
   if reach[i][t]:
    for j in range(N):reach[i][j]|=reach[t][j]
 assert not any(reach[i][i]for i in range(N));P={(vs[i],vs[j])for i in range(N)for j in range(N)if reach[i][j]};assert P==set(map(tuple,w['comparisons']))
 labels={v:int(x,2)for v,x in w['labels'].items()};Q={(x,y)for x,y in P if labels[x]&~labels[y]==0};assert Q==set(map(tuple,w['retained']))
 tris={(x,y,z)for x,y in P for u,z in P if y==u};assert not any((z,u)in P for x,y,z in tris for u in vs)
 assert all(any(e in Q for e in [(x,y),(x,z),(y,z)])for x,y,z in tris)
 rows=list(map(tuple,w['rows']));cols=list(map(tuple,w['columns']));assert set(rows)==P-Q
 assert set(cols)=={t for t in tris if any(e in P-Q for e in [(t[0],t[1]),(t[0],t[2]),(t[1],t[2])])}
 B=[[int(e==(x,y))-int(e==(x,z))+int(e==(y,z))for x,y,z in cols]for e in rows];assert B==w['B']
 diag=w['smith'];target=[[diag[i]if i==j else 0 for j in range(9*k)]for i in range(9*k)]
 assert multiply(multiply(w['U'],B),w['V'])==target;assert abs(det(w['U']))==abs(det(w['V']))==1
 # A one-cell matrix corruption is rejected, without changing a claimed poset.
 corrupted=[r[:]for r in B];corrupted[0][0]+=1;assert multiply(multiply(w['U'],corrupted),w['V'])!=target
 for graph,tree in [(P,w['spanning_tree_P']),(Q,w['spanning_tree_Q'])]:
  edges=set(map(tuple,tree));assert edges<=graph and len(edges)==N-1
  seen={vs[0]}
  for _ in vs:seen|={b for a,b in edges if a in seen}|{a for a,b in edges if b in seen}
  assert len(seen)==N
 checks.append(dict(k=k,states=N,relative_matrix_size=len(B),twos=diag.count(2),integer_identity=True,unimodular=True,corruption_rejected=True,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
 print('PASS independent integer witness',k,flush=True)
(D/'results/gluing-independent.json').write_text(json.dumps(dict(checks=checks,third_party_packages_used=False),indent=2)+'\n')
