"""Independent rational certificate for the antipodal-three-bit separation.
No SDP and no imported author implementation. All coordinate tree shapes are
generated independently of the truth table, including gratuitous splits.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import json

ones={3,4};zero=[0,1,2,5,6,7]
@lru_cache(None)
def shapes(xs,free):
 out=[(0,(xs,))]
 for i in free:
  rest=tuple(j for j in free if j!=i)
  left=tuple(x for x in xs if not(x>>i)&1)
  right=tuple(x for x in xs if (x>>i)&1)
  for da,la in shapes(left,rest):
   for db,lb in shapes(right,rest):
    out.append((1+max(da,db),la+lb))
 return tuple(out)

alltrees=shapes(tuple(range(8)),(0,1,2));valid=[]
for d,ls in alltrees:
 if all(len({x in ones for x in leaf})==1 for leaf in ls):
  z=[leaf for leaf in ls if leaf[0] not in ones]
  o=[leaf for leaf in ls if leaf[0] in ones]
  assert all(len(leaf)<=2 for leaf in z)
  assert sum(len(leaf)==2 for leaf in z)<=2
  assert len(z)>=4 and len(o)==2
  energy=sum(F(len(leaf)**2,36) for leaf in z)
  assert energy<=F(5,18)
  valid.append((d,len(z),len(o),energy))
assert min(d for d,a,b,e in valid)==3
assert min(max(a,b) for d,a,b,e in valid)==4

def transformed_bit(x,i):return ((x>>i)&1)^(1 if i in (0,1) else 0)
trees=[];partitions=[]
for last in range(3):
 first=[i for i in range(3) if i!=last]
 root={'query':first[0]}
 leaves={}
 for x in range(8):
  path=[(first[0],(x>>first[0])&1),(first[1],(x>>first[1])&1)]
  if transformed_bit(x,first[0])!=transformed_bit(x,first[1]):out=0
  else:path.append((last,(x>>last)&1));out=int(x in ones)
  assert out==int(x in ones)
  leaves.setdefault(tuple(path),{'out':out,'inputs':[]})['inputs'].append(x)
 tree={'last_coordinate':last,'weight':'1/3','leaves':[
  {'ordered_path':path,'output':v['out'],'inputs':v['inputs']} for path,v in sorted(leaves.items())]}
 assert sum(v['out']==0 for v in leaves.values())==4
 assert sum(v['out']==1 for v in leaves.values())==2
 trees.append(tree);partitions.append([v['inputs'] for v in leaves.values()])

def kernel(inds):
 C=[[F(0) for j in inds] for i in inds]
 for ls in partitions:
  lookup={x:k for k,leaf in enumerate(ls) for x in leaf}
  for a,i in enumerate(inds):
   for b,j in enumerate(inds):C[a][b]+=F(int(lookup[i]==lookup[j]),3)
 return C
C0=kernel(zero);C1=kernel(sorted(ones))
edges=[(a,b) for a in range(6) for b in range(a+1,6) if C0[a][b]]
assert len(edges)==6
assert all(sum(int(i in e) for e in edges)==2 for i in range(6))
B=[[F(int(i in edge)) for edge in edges] for i in range(6)]
for i,j in product(range(6),repeat=2):
 # Exact factor certificate: C0 = (I+B B^T)/3, hence PSD and >=I/3.
 assert C0[i][j]==(F(i==j)+sum(B[i][e]*B[j][e] for e in range(6)))/3
assert all(sum(row)==F(5,3) for row in C0)
assert sum(map(sum,C0))/36==F(5,18)
assert C1==[[F(1),F(0)],[F(0),F(1)]]
assert 2*(1-F(5,18))==F(13,9)
assert 2*(1-F(1,4))-F(13,9)==F(1,18)
out={'status':'PASS','truth':[int(x in ones) for x in range(8)],
 'all_function_independent_tree_shapes':len(alltrees),'correct_tree_realizations':len(valid),
 'minimum_depth':3,'minimum_deterministic_K':4,'maximum_zero_fiber_uniform_energy':str(max(e for d,a,b,e in valid)),
 'C0':[[str(v) for v in row] for row in C0],'C1':[[str(v) for v in row] for row in C1],
 'zero_order':zero,'edge_index_pairs':edges,'factor_certificate':'C0=(I+B B^T)/3; B unsigned vertex-edge incidence of C6',
 'trees':trees,'deterministic_error':'3/2','randomized_optimal_error':'13/9','strict_gap':'1/18',
 'scope':'Exact rational kernel/factor identities and exhaustive all244 tree shapes for one3-bit function. Arbitrary recovery theorem and universal mixture bound are analytic.'}
Path(__file__).with_name('exact_separation_results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ['trees','C0','C1']},indent=2))
