"""Independent integer chain-complex checks for controls and new mixed witness."""
from pathlib import Path
import json,itertools
import sympy as S
from sympy.matrices.normalforms import smith_normal_form
D=Path(__file__).resolve().parents[1]
def closure(p):
 p=set(p)
 while True:
  extra={(x,z)for x,y in p for v,z in p if v==y}
  if extra<=p:return p
  p|=extra
 def_unused=None
def verify(labels,p):
 n=len(labels);assert not any(x==y for x,y in p);assert closure(p)==p
 assert not any(b==c and d==e for a,b in p for c,d in p for e,f in p)
 q={(x,y)for x,y in p if labels[x]&~labels[y]==0};de=sorted(p-q);tri=sorted((x,y,z)for x,y in p for v,z in p if v==y)
 assert all(any(e in q for e in [(x,y),(x,z),(y,z)])for x,y,z in tri)
 tri=[t for t in tri if any(e in de for e in [(t[0],t[1]),(t[0],t[2]),(t[1],t[2])])]
 B=S.Matrix([[int(e==(x,y))-int(e==(x,z))+int(e==(y,z))for x,y,z in tri]for e in de]);diag=[abs(int(x))for x in smith_normal_form(B,domain=S.ZZ).diagonal()]
 def connected(rel):
  seen={0}
  while True:
   more={v for x,y in rel if x in seen or y in seen for v in [x,y]}
   if more<=seen:return len(seen)==n
   seen|=more
 return dict(n=n,relative_rows=de,triangles=tri,matrix=[list(map(int,B.row(i)))for i in range(B.rows)],smith=diag,H2=B.cols-sum(x!=0 for x in diag),free=B.rows-sum(x!=0 for x in diag),torsion=[x for x in diag if x>1],p_connected=connected(p),q_connected=connected(q))
checks={}
for generator in ['cycle','direct']:
 for name in ['torsion','twelve']:
  x=json.loads((D/'results'/f'binary-{generator}-{name}.json').read_text());assert x['status']=='sat'
  ans=verify(x['labels'],set(map(tuple,x['comparisons'])));assert ans['torsion']==[2]and ans['free']==(name=='twelve');checks[f'{generator}-{name}']=ans
pub=json.loads((D.parent/'handoff/review-work/two-bit-certificate-review-fcfcbb6a/smith.json').read_text());labels=[int(v,2)for v in pub['labels']]+[1];p=closure(list(map(tuple,pub['covers']))+[(9,6),(9,8)])
new=verify(labels,p);assert new['free']==1 and new['torsion']==[2]and new['p_connected']and new['q_connected']
new.update(labels=labels,comparisons=sorted(p),new_vertex=9,new_comparisons=[[9,6],[9,8]])
checks['new-connected-ten-state-mixed']=new
for name in ['rank-two-control13','rank-two-direct-control13','rank-two-12','rank-two-direct-12']:
 path=D/'results'/(name+'.json')
 if path.exists():
  x=json.loads(path.read_text())
  if x['status']=='sat':
   ans=verify(x['labels'],set(map(tuple,x['comparisons'])))
   assert ans['torsion']==[2,2]and ans['free']==0 and ans['H2']==0 and ans['p_connected']and ans['q_connected']
   checks[name]=ans
# Finite controls of the twin-padding lemma used to propagate n=11 exclusion.
padding=[]
for key in ['new-connected-ten-state-mixed','rank-two-control13']:
 source=checks[key]
 if key=='new-connected-ten-state-mixed':original=source['comparisons'];ll=source['labels']
 else:
  data=json.loads((D/'results/rank-two-control13.json').read_text());original=data['comparisons'];ll=data['labels']
 rel=set(map(tuple,original));n=len(ll)
 for v in range(n):
  ext=rel|{(n,y)for x,y in rel if x==v}|{(x,n)for x,y in rel if y==v}
  ans=verify(ll+[ll[v]],ext)
  assert ans['p_connected']and ans['q_connected']and ans['free']>=source['free']and len(ans['torsion'])>=len(source['torsion'])
  project=lambda x:v if x==n else x
  assert all((project(x),project(y))in rel for x,y in ext)
  padding.append(dict(source=key,cloned_vertex=v,free=ans['free'],torsion=ans['torsion']))
checks['twin-padding-controls']=padding
(D/'results/binary-integer.json').write_text(json.dumps(checks,indent=2)+'\n');print('PASS four solver controls and new connected ten-state Z + Z/2 witness')
