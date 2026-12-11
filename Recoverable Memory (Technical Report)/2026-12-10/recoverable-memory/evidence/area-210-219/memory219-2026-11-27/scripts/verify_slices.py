"""Independent integer inverse checks and direct residual-multicover enumeration."""
from pathlib import Path
from itertools import product
import json,time
D=Path(__file__).resolve().parents[1];out=[]
for data in json.loads((D/'results/star-slices.json').read_text()):
 k=data['k'];M=data['matrix'];A=data['scaled_inverse'];d=data['scale']
 assert M==[[int(i!=j)+int(i==0 and 1<=j<=k)for j in range(6)]for i in range(6)]
 assert all(sum(M[i][t]*A[t][j]for t in range(6))==d*(i==j)for i in range(6)for j in range(6))
 words=[];rect=[]
 for w in product(range(3),repeat=6):
  B=[i for i in range(6)if w[i]==0];C=[i for i in range(6)if w[i]==1]
  if sum(A[c][b]for b in B for c in C)==d:
   words.append(w);rect.append(tuple(6*b+c for b in B for c in C))
 assert len(words)==data['eligible']
 if k==2:
  blocked=[dict(cell=[i,j],required=M[i][j],available=sum(w[i]==0 and w[j]==1 for w in words))for i in range(6)for j in range(6)if sum(w[i]==0 and w[j]==1 for w in words)<M[i][j]]
  assert blocked==[dict(cell=[0,1],required=2,available=0),dict(cell=[0,2],required=2,available=0)]
  (D/'results/two-extra-star-obstruction.json').write_text(json.dumps(dict(matrix=M,scale=d,scaled_inverse=A,eligible_words=words,deficient_cells=blocked),indent=2)+'\n')
 by=[[i for i,cs in enumerate(rect)if t in cs]for t in range(36)]
 answers=set();seen=set();nodes=0;started=time.monotonic()
 def dfs(rem,selected):
  global nodes
  mask=sum(1<<i for i in selected)
  if mask in seen:return
  seen.add(mask);nodes+=1
  if time.monotonic()-started>60:raise TimeoutError('independent slice cap')
  if len(selected)==6:
   if not any(rem):answers.add(tuple(sorted(words[i]for i in selected)))
   return
  best=None
  for t,n in enumerate(rem):
   if n:
    opts=[i for i in by[t]if not(mask>>i&1)and all(rem[s]>0 for s in rect[i])]
    if len(opts)<n:return
    if best is None or len(opts)<len(best):best=opts
  if best is None:return
  for i in best:
   nxt=rem.copy()
   for t in rect[i]:nxt[t]-=1
   dfs(nxt,selected+[i])
 dfs(sum(M,[]),[])
 expected={tuple(sorted(map(tuple,option)))for option in data['options']};assert answers==expected
 out.append(dict(k=k,eligible=len(words),six_rectangle_decompositions=len(answers),residual_search_states=nodes,inverse_identity_checked=True,complete=True))
 print('PASS direct multicover',k,len(answers),'states',nodes,flush=True)
(D/'results/star-slices-independent.json').write_text(json.dumps(out,indent=2)+'\n')
