"""Independent direct CNF for signed-cycle witness and balanced component.
No Z3, no prior minimum. Uses explicit clauses, degree <=2 and !=1,
and one-hot layers. DRAT proof is checked separately by drat-trim.
"""
import sys,itertools,json,time,threading,argparse,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D.parent/'continuation-2026-11-26/vendor'))
from pysat.solvers import Glucose4
from pysat.formula import CNF
ap=argparse.ArgumentParser();ap.add_argument('--witness',action='store_true');ap.add_argument('--n',type=int,default=9);ap.add_argument('--single',action='store_true');ap.add_argument('--control',choices=['none','nine','twelve','torsion'],default='none');ap.add_argument('--generate-only',action='store_true');ap.add_argument('--seconds',type=int,default=120);a=ap.parse_args();n=12 if a.control=='twelve'else a.n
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
incident={e:[]for e in E};negative=[]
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
  flip=(u,v)==(0,2)
  # At nonzero free coordinates, enforce equal or opposite signs.
  for se,sf in itertools.product([0,1],repeat=2):
   if (se^sf)!=flip:b.add(*gate,-F[e],-sign[e]if se else sign[e],-sign[f]if sf else sign[f])
 pick=b.var('pick'+str((x,y,z)));b.add(-pick,tri)
 # pick => at least two deleted; triangle admissibility already gives <=2.
 for e,f in itertools.combinations(edges,2):b.add(-pick,de[e],de[f])
 for e in edges:
  b.add(-pick,-de[e],C[e]);incident[e].append(b.conj('arc'+str((x,y,z))+str(e),[pick,de[e]]))
 negative.append(b.conj('negative'+str((x,y,z)),[pick,de[xy],de[yz]]))
for e,arcs in incident.items():
 # Selected signed graph is a union of vertex-disjoint cycles: degree 0 or 2.
 for triple in itertools.combinations(arcs,3):b.add(*[-v for v in triple])
 for v in arcs:b.add(-v,*[w for w in arcs if w!=v])
par=negative[0]
for j,v in enumerate(negative[1:],1):par=b.xor('parity'+str(j),par,v)
b.add(par)
if a.control!='torsion'and not a.single:b.add(*F.values())
# Layer order eliminates length-three chains. The layers need not be actual
# heights: existence of such a layering is equivalent to height at most two.
h=[[b.var(f'layer{i}_{j}')for j in range(3)]for i in range(n)]
for row in h:
 b.add(*row)
 for x,y in itertools.combinations(row,2):b.add(-x,-y)
for (u,v),pe in p.items():
 for hu,hv in itertools.product(range(3),repeat=2):
  if hu>=hv:b.add(-pe,-h[u][hu],-h[v][hv])
if a.control=='none':
 for v in range(1,n):
  for hp,hv in itertools.product(range(3),repeat=2):
   if hp>hv:b.add(-h[v-1][hp],-h[v][hv])
  for hh in range(3):
   for lu,lv in itertools.product(range(4),repeat=2):
    if lu>lv:
     lits=[-h[v-1][hh],-h[v][hh]]
     for i,val in [(v-1,lu),(v,lv)]:lits.extend(-lab[i][k]if val>>k&1 else lab[i][k]for k in range(2))
     b.add(*lits)
if a.control!='none':
 if a.control=='twelve':
  d=json.loads((D.parent/'run-2026-11-26/results/binary-control.json').read_text());labels=d['labels'];rel=set(map(tuple,d['comparisons']))
 else:
  d=json.loads((D.parent/'handoff/review-work/two-bit-certificate-review-fcfcbb6a/smith.json').read_text());labels=[int(x,2)for x in d['labels']];rel=set(map(tuple,d['covers']))
  while True:
   more={(x,w)for x,y in rel for v,w in rel if v==y}
   if more<=rel:break
   rel|=more
 for e,v in p.items():b.add(v if e in rel else -v)
 for i,l in enumerate(labels):
  for k in range(2):b.add(lab[i][k]if l>>k&1 else -lab[i][k])
if a.witness:
 assert n==9 and a.single and a.control=='none'
 d=json.loads((D.parent/'handoff/review-work/two-bit-certificate-review-fcfcbb6a/smith.json').read_text());ll=[int(v,2)for v in d['labels']];rel=set(map(tuple,d['covers']))
 while True:
  more={(x,w)for x,y in rel for v,w in rel if v==y}
  if more<=rel:break
  rel|=more
 hh={}
 for v in range(n):hh[v]=max([hh[u]+1 for u,w in rel if w==v]+[0])
 order=sorted(range(n),key=lambda v:(hh[v],ll[v]));number={v:j for j,v in enumerate(order)};rel={(number[x],number[y])for x,y in rel}
 for e,v in p.items():b.add(v if e in rel else -v)
 for i,v in enumerate(order):
  for k in range(2):b.add(lab[i][k]if ll[v]>>k&1 else -lab[i][k])
name=('single-torsion-'+str(n)+('-control'if a.witness else ''))if a.single else 'binary-direct-'+a.control;cnf=CNF(from_clauses=b.clauses);cnf.to_file(D/'results'/(name+'.cnf'))
(D/'results'/(name+'-variables.json')).write_text(json.dumps(b.names,indent=2)+'\n')
if a.generate_only:
 print('CNF generated without solving',name,flush=True);sys.exit(0)
t=time.monotonic()
with Glucose4(bootstrap_with=cnf.clauses,with_proof=True)as solver:
 timer=threading.Timer(a.seconds,solver.interrupt);timer.start()
 try:res=solver.solve_limited(expect_interrupt=True)
 finally:timer.cancel()
 out=dict(n=n,status='sat'if res is True else 'unsat'if res is False else 'unknown',solver='Glucose4',seconds_cap=a.seconds,elapsed_seconds=time.monotonic()-t,variables=len(b.names),clauses=len(b.clauses),prior_minimum_dependency=False)
 if res is False:
  proof='\n'.join(solver.get_proof())+'\n';(D/'results'/(name+'.drat')).write_text(proof);out['proof_sha256']=hashlib.sha256(proof.encode()).hexdigest()
 if res is True:
  model=set(v for v in solver.get_model()if v>0);out.update(labels=[sum(1<<k for k,v in enumerate(row)if v in model)for row in lab],comparisons=[e for e,v in p.items()if v in model],free_rows=[e for e,v in F.items()if v in model])
(D/'results'/(name+'.json')).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
