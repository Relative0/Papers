from frontier import *
import time
out=Path(__file__).parent
start=time.perf_counter()
curve=risk_curve()
(out/'risk_curve_n3.json').write_text(json.dumps(encode(curve),indent=2)+'\n')
print('CURVE',json.dumps(encode([{k:v for k,v in s.items() if k!='dual'} for s in curve['segments']])),flush=True)
table=[]
for n,obj,risk,mode in [(3,'bayes','bayes','free'),(3,'bayes','state','free'),(3,'minimax','bayes','free'),(3,'minimax','state','free'),(3,'minimax','state','gate'),(3,'minimax','state','ppr'),(4,'minimax','state','free'),(4,'minimax','bayes','free'),(4,'minimax','state','gate'),(4,'minimax','state','ppr')]:
    r=solve(n,F(1,50),obj,risk,mode=mode);table.append(r)
    print('TABLE',n,obj,risk,mode,r['objective'],flush=True)
(out/'contract_comparison.json').write_text(json.dumps(encode(table),indent=2)+'\n')
costs=[]
for n,eta in [(3,F(2,5)),(3,F(9,20)),(3,F(1,2)),(4,F(2,5))]:
    r=min_samples(n,F(1,50),eta);costs.append(r)
    print('COST',n,eta,r.get('max_expected_samples','infeasible'),flush=True)
for mode in ('gate','ppr'):
    r=min_samples(4,F(1,50),F(2,5),mode);costs.append(r)
    print('CONDITIONAL COST',mode,r.get('max_expected_samples','infeasible'),flush=True)
(out/'fixed_error_costs.json').write_text(json.dumps(encode(costs),indent=2)+'\n')
print('SECONDS',time.perf_counter()-start)
