"""Independent direct CNF for two disjoint signed-cycle components; Q connected.
No Z3, no prior minimum. Uses explicit clauses, degree <=2 and !=1,
and one-hot layers. DRAT proof is checked separately by drat-trim.
"""
import sys,itertools,json,time,threading,argparse,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D.parent/'continuation-2026-11-26/vendor'))
from pysat.solvers import Glucose4
from pysat.formula import CNF
ap=argparse.ArgumentParser();ap.add_argument('--control',choices=['none','thirteen'],default='none');ap.add_argument('--canonical-control',action='store_true');ap.add_argument('--n',type=int,default=11);ap.add_argument('--generate-only',action='store_true');ap.add_argument('--seconds',type=int,default=120);a=ap.parse_args();n=13 if a.control=='thirteen'else a.n
class Builder:
 def __init__(self):self.clauses=[];self.names={}
 def var(self,name):
  if name not in self.names:self.names[name]=len(self.names)+1
  return self.names[name]
 def add(self,*lits):self.clauses.append(list(lits))
 def conj(self,name,lits):
  v=self.var(name)
  for x in lits:self.add(-v,x)
  self.add(v,*[-x for x in lits]);return v
 def disj(self,name,lits):
  v=self.var(name)
  for x in lits:self.add(v,-x)
  self.add(-v,*lits);return v
 def xor(self,name,x,y):
  v=self.var(name)
  for xx,yy,vv in itertools.product([0,1],repeat=3):
   if vv!=(xx^yy):self.add(-x if xx else x,-y if yy else y,-v if vv else v)
  return v
b=Builder();E=list(itertools.combinations(range(n),2));p={e:b.var('p'+str(e))for e in E};C={e:b.var('C'+str(e))for e in E};F={e:b.var('F'+str(e))for e in E};sign={e:b.var('sign'+str(e))for e in E};lab=[[b.var(f'label{i}_{k}')for k in range(2)]for i in range(n)]
de={}
for e in E:
 u,v=e;bad=[b.conj(f'bad{u}_{v}_{k}',[lab[u][k],-lab[v][k]])for k in range(2)];desc=b.disj('descent'+str(e),bad);de[e]=b.conj('deleted'+str(e),[p[e],desc]);b.add(-C[e],de[e]);b.add(-F[e],de[e])
incident={e:[]for e in E};negative=[];incident2={e:[]for e in E};negative2=[]
for e in E:b.add(-C[e],-F[e])
for x,y,z in itertools.combinations(range(n),3):
 edges=[(x,y),(x,z),(y,z)];xy,xz,yz=edges;tri=b.conj('tri'+str((x,y,z)),[p[xy],p[yz]])
 b.add(-tri,p[xz]);b.add(-tri,*[-de[e]for e in edges])
 for e in edges:
  # tri & deleted[e] & no other deletion => reject singleton's C and F.
  prefix=[-tri,-de[e]]+[de[f]for f in edges if f!=e]
  b.add(*prefix,-C[e]);b.add(*prefix,-F[e])
 for u,v in itertools.combinations(range(3),2):
  e,f=edges[u],edges[v];gate=[-tri,-de[e],-de[f]]
  for A in [C,F]:b.add(*gate,-A[e],A[f]);b.add(*gate,A[e],-A[f])
 pick=b.var('pick'+str((x,y,z)));b.add(-pick,tri)
 # pick => at least two deleted; triangle admissibility already gives <=2.
 for e,f in itertools.combinations(edges,2):b.add(-pick,de[e],de[f])
 for e in edges:
  b.add(-pick,-de[e],C[e]);incident[e].append(b.conj('arc'+str((x,y,z))+str(e),[pick,de[e]]))
 negative.append(b.conj('negative'+str((x,y,z)),[pick,de[xy],de[yz]]))
 pick2=b.var('pickB'+str((x,y,z)));b.add(-pick2,tri)
 for e,f in itertools.combinations(edges,2):b.add(-pick2,de[e],de[f])
 for e in edges:
  b.add(-pick2,-de[e],F[e]);incident2[e].append(b.conj('arcB'+str((x,y,z))+str(e),[pick2,de[e]]))
 negative2.append(b.conj('negativeB'+str((x,y,z)),[pick2,de[xy],de[yz]]))
for e,arcs in incident.items():
 # Selected signed graph is a union of vertex-disjoint cycles: degree 0 or 2.
 for triple in itertools.combinations(arcs,3):b.add(*[-v for v in triple])
 for v in arcs:b.add(-v,*[w for w in arcs if w!=v])
par=negative[0]
for j,v in enumerate(negative[1:],1):par=b.xor('parity'+str(j),par,v)
b.add(par)
for e,arcs in incident2.items():
 for triple in itertools.combinations(arcs,3):b.add(*[-v for v in triple])
 for v in arcs:b.add(-v,*[w for w in arcs if w!=v])
par=negative2[0]
for j,v in enumerate(negative2[1:],1):par=b.xor('parityB'+str(j),par,v)
b.add(par)
# Exact undirected Q-reachability from vertex 0 in at most n-1 steps.
Q={e:b.conj('kept'+str(e),[p[e],-de[e]])for e in E}
reach=[b.var('reach0_'+str(v))for v in range(n)]
for v in range(n):b.add(reach[v]if v==0 else -reach[v])
for k in range(1,n):
 after=[]
 for v in range(n):
  terms=[reach[v]]+[b.conj(f'step{k}_{u}_{v}',[Q[tuple(sorted((u,v)))],reach[u]])for u in range(n)if u!=v]
  after.append(b.disj(f'reach{k}_{v}',terms))
 reach=after
for v in reach:b.add(v)
# Layer order eliminates length-three chains. The layers need not be actual
# heights: existence of such a layering is equivalent to height at most two.
h=[[b.var(f'layer{i}_{j}')for j in range(3)]for i in range(n)]
for row in h:
 b.add(*row)
 for x,y in itertools.combinations(row,2):b.add(-x,-y)
for (u,v),pe in p.items():
 for hu,hv in itertools.product(range(3),repeat=2):
  if hu>=hv:b.add(-pe,-h[u][hu],-h[v][hv])
if a.control=='none' or a.canonical_control:
 for v in range(1,n):
  for hp,hv in itertools.product(range(3),repeat=2):
   if hp>hv:b.add(-h[v-1][hp],-h[v][hv])
  for hh in range(3):
   for lu,lv in itertools.product(range(4),repeat=2):
    if lu>lv:
     lits=[-h[v-1][hh],-h[v][hh]]
     for i,val in [(v-1,lu),(v,lv)]:lits.extend(-lab[i][k]if val>>k&1 else lab[i][k]for k in range(2))
     b.add(*lits)
if a.control=='thirteen':
 d=json.loads((D.parent/'handoff/review-work/connected-rank-two-a90f29f1/witness.json').read_text());rel=set(map(tuple,d['covers']))
 while True:
  more={(x,w)for x,y in rel for v,w in rel if v==y}
  if more<=rel:break
  rel|=more
 order=[]
 while len(order)<n:order.append(next(v for v in sorted(d['labels'])if v not in order and all(x in order for x,y in rel if y==v)))
 if a.canonical_control:
  heights={}
  for v in order:heights[v]=max([heights[x]+1 for x,y in rel if y==v]+[0])
  order.sort(key=lambda v:(heights[v],int(d['labels'][v],2)))
 labels=[int(d['labels'][v],2)for v in order];rel={(order.index(x),order.index(y))for x,y in rel}
 for e,v in p.items():b.add(v if e in rel else -v)
 for i,l in enumerate(labels):
  for k in range(2):b.add(lab[i][k]if l>>k&1 else -lab[i][k])
# Each unanchored unbalanced component has >=9 supporting vertices. This
# uses the independently proof-certified n=8 single-factor exclusion and
# restriction to component supports; see the report for the inherited-relation lemma.
supports=[]
for tag,A in [('A',C),('B',F)]:
 sv=[b.disj('support'+tag+str(v),[A[e]for e in E if v in e])for v in range(n)]
 for subset in itertools.combinations(sv,n-8):b.add(*subset)
 supports.append(sv)
# Local separation clauses, implied by transitivity, admissibility, closed
# component memberships and disjoint colors. They are independently SAT-checked.
separation=[]
for x,y,z in itertools.combinations(range(n),3):
 xy,xz,yz=(x,y),(x,z),(y,z)
 for A,B in [(C,F),(F,C)]:
  separation.extend([[-A[xy],-B[yz]],[-A[xy],-B[xz],-p[yz]],[-A[xz],-B[yz],-p[xy]]])
for clause in separation:b.add(*clause)
if a.control=='none' or a.canonical_control:
 # Interchange the two color memberships to make the earliest colored row A.
 ordered=list(E)
 for j,e in enumerate(ordered):b.add(-F[e],*[C[f]for f in ordered[:j]])
 # Global interchange of the two Boolean coordinates, then resort within layers,
 # makes the first unequal label 01. This does not alter either poset.
 one=[b.conj('label01_'+str(v),[lab[v][0],-lab[v][1]])for v in range(n)]
 two=[b.conj('label10_'+str(v),[-lab[v][0],lab[v][1]])for v in range(n)]
 for v in range(n):b.add(-two[v],*one[:v])
name='rank-two-pruned-'+(str(n)if a.control=='none'else ('control13-canonical' if a.canonical_control else 'control13'));cnf=CNF(from_clauses=b.clauses);cnf.to_file(D/'results'/(name+'.cnf'))
(D/'results'/(name+'-variables.json')).write_text(json.dumps(b.names,indent=2)+'\n')
if a.generate_only:
 print('CNF generated without solving',name,flush=True);sys.exit(0)
t=time.monotonic()
with Glucose4(bootstrap_with=cnf.clauses,with_proof=True)as solver:
 timer=threading.Timer(a.seconds,solver.interrupt);timer.start()
 try:res=solver.solve_limited(expect_interrupt=True)
 finally:timer.cancel()
 out=dict(n=n,status='sat'if res is True else 'unsat'if res is False else 'unknown',solver='Glucose4',seconds_cap=a.seconds,elapsed_seconds=time.monotonic()-t,variables=len(b.names),clauses=len(b.clauses),support_minimum='independently certified single-torsion-8.cnf',local_separation_clauses=len(separation))
 if res is False:
  proof='\n'.join(solver.get_proof())+'\n';(D/'results'/(name+'.drat')).write_text(proof);out['proof_sha256']=hashlib.sha256(proof.encode()).hexdigest()
 if res is True:
  model=set(v for v in solver.get_model()if v>0);out.update(labels=[sum(1<<k for k,v in enumerate(row)if v in model)for row in lab],comparisons=[e for e,v in p.items()if v in model],second_component_rows=[e for e,v in F.items()if v in model])
(D/'results'/(name+'.json')).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
