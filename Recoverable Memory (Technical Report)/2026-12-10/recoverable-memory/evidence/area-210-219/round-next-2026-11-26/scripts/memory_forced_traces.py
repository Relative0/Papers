"""Short raw-row propagation refutations for the 22 residual covers."""
from pathlib import Path
import itertools,json
D=Path(__file__).resolve().parents[1];T=list(itertools.permutations(range(7),3));ti={t:j for j,t in enumerate(T)}
cases=json.loads((D/'results/memory-completions.json').read_text())['records'];out=[]
for k,c in enumerate(cases):
 cells=[tuple(ti[t]for t in itertools.product(*[[x for x in range(7)if w[x]==i]for i in range(3)]))for w in c['candidate_rows']]
 rem=c['remaining'].copy();pool=set(range(len(cells)));chosen=[];trace=[];conflict=None
 for step in range(100):
  pool={i for i in pool if all(rem[t]>0 for t in cells[i])}
  options={t:[i for i in sorted(pool)if t in cells[i]]for t,v in enumerate(rem)if v}
  missing=next((t for t,ids in options.items()if len(ids)<rem[t]),None)
  if missing is not None:
   conflict=dict(rule='insufficient candidates',target=missing,demand=rem[missing],candidates=options[missing]);break
  forced=next((t for t,ids in options.items()if len(ids)==rem[t]),None)
  if forced is None:break
  take=options[forced];trace.append(dict(target=forced,demand=rem[forced],forced_rows=take))
  for i in take:
   pool.remove(i);chosen.append(i)
   for t in cells[i]:rem[t]-=1
  if min(rem)<0:
   conflict=dict(rule='overfilled target',target=next(t for t,n in enumerate(rem)if n<0),selected_rows=chosen);break
 assert conflict is not None,('needs a branch',k,trace)
 out.append(dict(case=k,block=c['block'],example=c['example'],trace=trace,conflict=conflict))
(D/'results/memory-forced-traces.json').write_text(json.dumps(dict(cases=len(out),records=out),indent=2)+'\n');print('PASS',len(out),'raw-row propagation refutations; max steps',max(len(x['trace'])for x in out))
