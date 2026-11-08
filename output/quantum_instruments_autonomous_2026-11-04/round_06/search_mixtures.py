"""Bounded discovery; exact rational KKT certification required for separation.
Budget: all256 Boolean n3, then at most512 seeded Boolean n4; stop on first
exact separation. At most4000 distinct reduced partitions/function. No installs.
"""
from functools import lru_cache
from pathlib import Path
import itertools,json,random,time
import numpy as np
from scipy.optimize import minimize
import sympy as sp
P=Path(__file__).parent
CAP=4000
def trees(f):
 n=len(f).bit_length()-1
 @lru_cache(None)
 def rec(mask,value):
  xs=tuple(x for x in range(1<<n) if x&mask==value)
  if len({f[x] for x in xs})==1:
   leaf=sum(1<<x for x in xs);return {(leaf,):{'out':f[xs[0]]}}
  out={}
  for i in range(n):
   if mask>>i&1:continue
   a=rec(mask|1<<i,value);b=rec(mask|1<<i,value|1<<i)
   for pa,ta in a.items():
    for pb,tb in b.items():
     part=tuple(sorted(pa+pb));out.setdefault(part,{'query':i,'zero':ta,'one':tb})
     if len(out)>CAP:raise OverflowError
  return out
 return rec(0,0)
def certificate(C,qn):
 # Reconstruct an exact KKT point on discovered support, then verify all signs.
 support=[i for i,q in enumerate(qn) if q>1e-7]
 k=len(support);B=C.extract(support,support)
 system=B.row_join(-sp.ones(k,1)).col_join(sp.ones(1,k).row_join(sp.zeros(1,1)))
 rhs=sp.zeros(k,1).col_join(sp.ones(1,1))
 sol=list(sp.linsolve((system,rhs)))
 if not sol:return None
 vals=sol[0];free=set().union(*(z.free_symbols for z in vals))
 vals=[v.subs({s:0 for s in free}) for v in vals]
 q=sp.zeros(C.rows,1)
 for i,z in zip(support,vals[:-1]):q[i]=z
 lam=vals[-1]
 if any(x<0 for x in q) or sum(q)!=1 or any(x<lam for x in C*q):return None
 assert (q.T*C*q)[0]==lam
 return {'q':[str(x) for x in q],'value':str(lam)}
def run(f):
 ts=trees(f);parts=list(ts);ys=sorted(set(f));M=len(parts)
 profiles=[]
 for part in parts:
  profiles.append([sum(f[(leaf&-leaf).bit_length()-1]==y for leaf in part) for y in ys])
 K=min(map(max,profiles)); certs={}; minval=1.
 for y in ys:
  xs=[x for x,v in enumerate(f) if v==y];C=np.zeros((len(xs),len(xs)),dtype=int)
  for part in parts:
   for leaf in part:
    v=np.array([int(bool(leaf>>x&1)) for x in xs]);C+=np.outer(v,v)
  # Merge identical rows, an exact quotient preserving minimum quadratic value.
  _,indices=np.unique(C,axis=0,return_index=True);indices=sorted(indices)
  B=C[np.ix_(indices,indices)];Cf=B.astype(float)/M
  result=minimize(lambda q: q@Cf@q,np.ones(len(B))/len(B),jac=lambda q:2*Cf@q,
   bounds=[(0,1)]*len(B),constraints={'type':'eq','fun':lambda q:q.sum()-1,'jac':lambda q:np.ones(len(q))},
   method='SLSQP',options={'maxiter':300,'ftol':1e-12})
  if not result.success:raise RuntimeError(result.message)
  minval=min(minval,result.fun)
  if result.fun<=1/K+1e-7:return None,{'partitions':M,'K':K,'uniform_score':minval}
  exact=certificate(sp.Matrix(B.tolist())/M,result.x)
  if exact is None:return None,{'partitions':M,'K':K,'status':'uncertified numerical candidate'}
  assert sp.Rational(exact['value'])>sp.Rational(1,K)
  certs[str(y)]={'inputs':xs,'representatives':[xs[i] for i in indices],
    'collision_numerators':B.tolist(), 'denominator':M,**exact}
 val=min(sp.Rational(v['value']) for v in certs.values())
 return {'n':len(f).bit_length()-1,'depth_budget':len(f).bit_length()-1,'truth_lsb_first':f,
  'deterministic_K':K,'deterministic_error':str(2*(1-sp.Rational(1,K))),
  'mixture_error':str(2*(1-val)), 'weights':[str(sp.Rational(1,M))]*M,
  'trees':[ts[p] for p in parts],'partitions':parts,'profiles':profiles,'fiber_certificates':certs},{}
randomizer=random.Random(20261104);started=time.time();counts={'functions':0,'skipped_cap':0,'solver_failures':0};candidate=None
cases=[tuple((code>>x)&1 for x in range(8)) for code in range(256)]
cases += [tuple(randomizer.randrange(2) for _ in range(16)) for _ in range(512)]
for f in cases:
 counts['functions']+=1
 try:candidate,meta=run(f)
 except OverflowError:counts['skipped_cap']+=1;continue
 except RuntimeError:counts['solver_failures']+=1;continue
 if candidate:break
out={'status':'CERTIFIED_SEPARATION' if candidate else 'NO_CERTIFIED_SEPARATION_IN_BUDGET',
 'budget':'256 exhaustive Boolean n3 followed by512 seeded Boolean n4, cap4000 distinct reduced partitions/function, stop at first certified separation',
 'counts':counts,'elapsed_seconds':time.time()-started,'candidate':candidate,
 'versions':{'numpy':np.__version__,'sympy':sp.__version__}}
(P/'search_results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='candidate'},indent=2))
if candidate:print({k:candidate[k] for k in ['n','truth_lsb_first','deterministic_K','deterministic_error','mixture_error']})
