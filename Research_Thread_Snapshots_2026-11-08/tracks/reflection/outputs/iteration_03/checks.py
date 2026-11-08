from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from pathlib import Path
import json

@lru_cache(None)
def trees(d):
 return (0,1) if d==0 else (0,1)+tuple(product(trees(d-1),repeat=2))
def prob(bit,p): return p if bit else 1-p
def evaluate(tree,h,lam):
 risk=F(0); count=F(0)
 for theta,n1,d1,n2,d2,e in product((0,1),repeat=6):
  mass=prob(theta,F(1,4))*prob(n1,F(1,4))*prob(n2,F(1,4))*prob(d1,h)*prob(d2,h)*prob(e,lam)
  node=tree; state=theta; used=0
  for noise,flip in ((n1,d1),(n2,d2)):
   if not isinstance(node,tuple): break
   node=node[state^noise]; state^=flip; used+=1
  action=state^(e*node)
  risk+=mass*(node!=action); count+=mass*used
 return risk,count
def optimum_formula(h,lam,c):
 return F(1,4)-max(F(0),F(3,32)*(1-lam)*(1-2*h)-h/2-F(11,8)*c)
def main():
 records=[]; cases=0
 for hi,li in product(range(9),range(5)):
  h=F(hi,16); lam=F(li,4)
  pairs=[evaluate(t,h,lam) for t in trees(2)]
  threshold=(3*(1-lam)-(22-6*lam)*h)/44
  costs={F(0),F(1,128),F(1,16),max(F(0),threshold),max(F(0),threshold-F(1,1024)),max(F(0),threshold+F(1,1024))}
  for c in costs:
   actual=min(r+c*n for r,n in pairs)
   assert actual==optimum_formula(h,lam,c),(h,lam,c,actual)
   cases+=1
  records.append({'h':str(h),'lambda':str(lam),'risk_probe_after_1':str(evaluate((0,(0,1)),h,lam)[0]),'threshold':str(threshold)})
 assert evaluate((0,0),F(1,16),F(1,4))[0]==F(9,32)
 assert evaluate((0,(0,1)),F(1,16),F(1,4))==(F(225,1024),F(11,8))
 assert optimum_formula(F(1,16),F(1,4),F(1,128))==F(59,256)
 mandatory=min(evaluate(t,F(1,4),F(0))[0] for t in trees(2) if isinstance(t,tuple) and all(isinstance(x,tuple) for x in t))
 assert mandatory==F(3,8)
 result={'status':'all exact assertions passed','policies':38,'atoms_per_policy':64,'frontier_cases':cases,'formula':'R*=1/4-max(0,3(1-lambda)(1-2h)/32-h/2-11c/8)',
 'parameter_domain':'0<=h<=1/2; 0<=lambda<=1; c>=0; no final action delay',
 'example':{'h':'1/16','lambda':'1/4','cost':'1/128','optimal_total_risk':'59/256','no_probe_risk':'1/4','mandatory_one_gross_risk':'9/32','adaptive_gross_risk':'225/1024','expected_probes':'11/8'},
 'forced_two_example':{'h':'1/4','lambda':'0','cost':'0','risk':'3/8','no_probe_risk':'1/4'},'records':records}
 Path(__file__).with_name('checks.json').write_text(json.dumps(result,indent=2))
 print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))
if __name__=='__main__':main()
