"""Independent clique tables, integral support rank, and direct Counter row joins."""
import itertools,json,importlib.util
from pathlib import Path
from collections import Counter
import sympy as S
D=Path(__file__).resolve().parents[1];H=D.parent/'handoff/review-work/recoverable-memory-s7-area216-1af3c9bd'
s=importlib.util.spec_from_file_location('prior',H/'independent.py');r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
tables=json.loads((D/'results/memory218-tables.json').read_text())
# Regenerate each catalogue from clique biorthogonality, not multicover search.
options={};cliques={}
for key,table in tables.items():
 M=table['matrix'];A=table['inverse'];d=table['scale'];assert all(sum(M[i][k]*A[k][j]for k in range(6))==d*(i==j)for i in range(6)for j in range(6))
 boxes=[(a,b)for a in range(1,64)for b in range(1,64)if not a&b and sum(A[j][i]for i in range(6)if a>>i&1 for j in range(6)if b>>j&1)==d]
 def cross(b,a):return sum(A[j][i]for i in range(6)if a>>i&1 for j in range(6)if b>>j&1)
 arcs=[set()for _ in boxes]
 for i,(a,b)in enumerate(boxes):
  for j in range(i+1,len(boxes)):
   c,e=boxes[j]
   if cross(b,c)==0 and cross(e,a)==0:arcs[i].add(j)
 result=set();max_size=0
 def dfs(chosen,allowed):
  global max_size
  max_size=max(max_size,len(chosen))
  if len(chosen)==6:
   rectangles=[boxes[i]for i in chosen]
   assert all(sum(bool(a>>i&1)and bool(b>>j&1)for a,b in rectangles)==M[i][j]for i in range(6)for j in range(6))
   result.add(tuple(sorted(''.join('0'if a>>j&1 else '1'if b>>j&1 else '2'for j in range(6))for a,b in rectangles)));return
  for j in sorted(allowed):dfs(chosen+[j],{k for k in allowed&arcs[j]if k>j})
 dfs([],set(range(len(boxes))))
 assert result==set(map(tuple,table['options']))
 options[key]=sorted(result);cliques[key]=dict(vertices=len(boxes),edges=sum(map(len,arcs)),six_cliques=len(result),max_clique_capped_at_six=max_size)
# Binary-cocycle coverage: all weight-eight supports are xor's of adjacent stars.
faces=list(itertools.combinations(range(7),3));fi={f:i for i,f in enumerate(faces)}
def star(e):return sum(1<<j for j,t in enumerate(faces)if set(e)<=set(t))
basis=[star(e)for e in itertools.combinations(range(1,7),2)];words={0}
for g in basis:words|={x^g for x in words}
assert len(words)==32768
w8={x for x in words if x.bit_count()==8};claimed={star((c,a))^star((c,b))for c in range(7)for a,b in itertools.combinations([x for x in range(7)if x!=c],2)}
assert len(w8)==105 and claimed==w8
support=[(0,a,x)for a in [1,2]for x in range(3,7)]
B=S.Matrix([[sum((-1)**j for j in range(4)if tuple(v for k,v in enumerate(tet)if k!=j)==f)for f in support]for tet in itertools.combinations(range(7),4)])
assert B.rank()==7 and B*S.ones(8,1)==S.zeros(35,1)
T=list(itertools.permutations(range(7),3));allwords=[w for w in itertools.product(range(3),repeat=7)if len(set(w))==3]
cover={w:Counter({t:1 for t in itertools.product(*[[x for x in range(7)if w[x]==i]for i in range(3)])})for w in allwords}
def domain(x,ex):
 out=[]
 for role in range(3):
  extra=[t for t in ex if x in t and t[role]==x]
  if not extra:continue
  a,b=[j for j in range(3)if j!=role]
  if len(extra)==2:
   # Their common star center has the same other role, so extras are parallel.
   assert extra[0][a]==extra[1][a]or extra[0][b]==extra[1][b]
   assert not options['parallel'];continue
  t=extra[0];coords=[t[a],t[b]]+[y for y in range(7)if y not in t]
  for template in options['single']:
   rows=set()
   for text in template:
    w=[role]*7
    for y,v in zip(coords,text):w[y]=(a,b,role)[int(v)]
    rows.add(tuple(w))
   out.append((role,frozenset(rows)))
 return out
cert=json.loads((D/'results/memory218.json').read_text());checks=[]
for block in cert['blocks']:
 ex=list(map(tuple,block['extras']));cap=Counter({t:1 for t in T});cap.update(ex);core=block['certificate']['core'];domains={x:domain(x,ex)for x in core}
 def count(xs):
  def go(k,prior,rows):
   if k==len(xs):return 1
   x=xs[k];total=0
   for role,new in domains[x]:
    if any({w for w in old if w[x]==role}!={w for w in new if w[y]==j}for y,j,old in prior):continue
    union=rows|new
    if len(union)>20:continue
    sc=Counter()
    for w in union:sc.update(cover[w])
    if any(v>cap[t]for t,v in sc.items()):continue
    total+=go(k+1,prior+[(x,role,new)],union)
   return total
  return go(0,[],frozenset())
 assert count(core)==0
 positive=[count([x for x in core if x!=y])for y in core];assert positive==block['certificate']['deletion_positive_counts']
 checks.append(dict(core=core,deletion_positive_counts=positive))
# Blind-to-origin encoder: first matching row for each permutation.
rows=json.loads((D.parent/'run-2026-11-26/results/memory217.json').read_text())['control_rows'];histories=0
for p in itertools.permutations(range(7)):
 w=next(w for w in rows if all(w[p[i]]==i for i in range(3)))
 for i in range(3):assert w[p[i]]==i;histories+=1
assert histories==15120
out=dict(classes=len(checks),all_excluded=True,binary_weight8_supports=105,signed_support_kernel_dimension=1,clique_tables=cliques,checks=checks,positive_histories=histories)
(D/'results/memory218-verify.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items()if k!='checks'},indent=2))
