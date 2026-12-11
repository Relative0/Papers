"""Independent rational rank and direct multicover catalog check."""
from pathlib import Path
from itertools import product
from fractions import Fraction
import json,time
D=Path(__file__).resolve().parents[1];data=json.loads((D/'results/catalogs.json').read_text());results=[]
def rank(M):
 A=[[Fraction(v)for v in row]for row in M];r=0
 for j in range(6):
  piv=next((i for i in range(r,6)if A[i][j]),None)
  if piv is None:continue
  A[r],A[piv]=A[piv],A[r];den=A[r][j];A[r]=[v/den for v in A[r]]
  for i in range(6):
   if i!=r:
    factor=A[i][j];A[i]=[v-factor*w for v,w in zip(A[i],A[r])]
  r+=1
 return r
for case in data:
 n=case['id'];M=case['matrix'];edges=list(map(tuple,case['extras']));assert M==[[int(i!=j)+edges.count((i,j))for j in range(6)]for i in range(6)]
 if case['status']=='singular skipped':assert rank(M)<6;results.append(dict(id=n,status='singular verified; unused'));continue
 if not case['status'].startswith('complete'):results.append(dict(id=n,status='incomplete unused'));continue
 A=case['scaled_inverse'];den=case['scale'];assert all(sum(M[i][k]*A[k][j]for k in range(6))==den*(i==j)for i in range(6)for j in range(6))
 words=[];cells=[]
 for w in product(range(3),repeat=6):
  B=[i for i in range(6)if w[i]==0];C=[i for i in range(6)if w[i]==1]
  if sum(A[c][b]for c in C for b in B)==den:words.append(w);cells.append(tuple(6*b+c for b in B for c in C))
 assert len(words)==case['eligible']
 if not edges:
  assert len(words)==12 and all(len(c)==5 for c in cells)and case['options']==[]
  results.append(dict(id=n,status='zero-excess area obstruction verified',eligible=12));continue
 by=[[i for i,c in enumerate(cells)if t in c]for t in range(36)];answers=set();seen=set();nodes=0;started=time.monotonic()
 def visit(rem,taken):
  global nodes
  mask=sum(1<<i for i in taken)
  if mask in seen:return
  seen.add(mask);nodes+=1
  if time.monotonic()-started>60:raise TimeoutError('catalog independent ceiling')
  if len(taken)==6:
   if not any(rem):answers.add(tuple(sorted(words[i]for i in taken)))
   return
  best=None
  for t,k in enumerate(rem):
   if k:
    opts=[i for i in by[t]if not(mask>>i&1)and all(rem[s]>0 for s in cells[i])]
    if len(opts)<k:return
    if best is None or len(opts)<len(best):best=opts
  if best is None:return
  for i in best:
   nxt=rem.copy()
   for t in cells[i]:nxt[t]-=1
   visit(nxt,taken+[i])
 visit(sum(M,[]),[])
 assert answers=={tuple(sorted(map(tuple,option)))for option in case['options']}
 results.append(dict(id=n,status='complete direct multicover verified',eligible=len(words),options=len(answers),nodes=nodes))
 print('PASS catalog',n,len(words),len(answers),'states',nodes,flush=True)
(D/'results/catalogs-independent.json').write_text(json.dumps(dict(catalogs=results,all_used_catalogs_complete=True),indent=2)+'\n')
