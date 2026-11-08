from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from pathlib import Path
import json

@lru_cache(None)
def trees(n):
 if n==0:return (0,1)
 return (0,1)+tuple((a,b) for a in trees(n-1) for b in trees(n-1))
def bern(x,p):return p if x else 1-p
def evaluate(tree,h,lam):
 loss=F(0);num=F(0)
 for theta,n1,d1,n2,d2,E in product((0,1),repeat=6):
  mass=bern(theta,F(1,4))*bern(n1,F(1,4))*bern(n2,F(1,4))*bern(d1,h)*bern(d2,h)*bern(E,lam)
  t=tree;state=theta;count=0
  for noise,flip in ((n1,d1),(n2,d2)):
   if not isinstance(t,tuple):break
   y=state^noise;t=t[y];state^=flip;count+=1
  assert isinstance(t,int)
  action=state^(E*t)
  loss+=mass*(action!=t);num+=mass*count
 return loss,num

def main():
 count=0
 for hi in range(9):
  h=F(hi,16)
  for li in range(5):
   lam=F(li,4)
   vals=[evaluate(t,h,lam) for t in trees(2)]
   threshold=(3*(1-lam)-(22-6*lam)*h)/44
   costs={F(0),F(1,128),F(1,20),max(F(0),threshold),max(F(0),threshold-F(1,1024)),max(F(0),threshold+F(1,1024))}
   for c in costs:
    brute=min(r+c*n for r,n in vals)
    formula=F(1,4)-max(F(0),3*(1-lam)*(1-2*h)/32-h/2-11*c/8)
    assert brute==formula,(h,lam,c,brute,formula)
    count+=1
 adaptive=(0,(0,1))
 gross,n=evaluate(adaptive,F(1,16),F(1,4))
 assert gross==F(225,1024) and n==F(11,8)
 assert gross+n*F(1,128)==F(59,256)
 one=min(evaluate(t,F(1,16),F(1,4))[0] for t in trees(1) if isinstance(t,tuple))
 assert one==F(9,32)
 mandatory=[t for t in trees(2) if isinstance(t,tuple) and all(isinstance(x,tuple) for x in t)]
 mandatory_value=min(evaluate(t,F(1,4),F(0))[0] for t in mandatory)
 assert mandatory_value==F(3,8)
 result={'status':'all independent exact assertions passed','policies':len(trees(2)),'atoms_per_policy':64,'parameter_cost_cases':count,
         'worked_partial':{'gross':str(gross),'expected_probes':str(n),'total':'59/256','no_probe':'1/4','mandatory_one_gross':str(one)},
         'mandatory_two_h_one_quarter_sealed':str(mandatory_value),
         'frontier':'1/4 - max(0, 3(1-lambda)(1-2h)/32-h/2-11c/8)'}
 Path(__file__).with_name('checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
