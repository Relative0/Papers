"""Independent nonrecursive blocked-target certificates for every two-leaf join."""
import json,itertools,importlib.util
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parents[1];H=D.parent/'handoff/review-work/recoverable-memory-s7-area216-1af3c9bd'
s=importlib.util.spec_from_file_location('v',D/'scripts/memory217_verify.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
# Import above independently regenerated all templates and replayed on-star checks.
s=importlib.util.spec_from_file_location('p',H/'prepare.py');p=importlib.util.module_from_spec(s);s.loader.exec_module(p)
weights=p.cochains();supports=p.signed_supports();assert {k:val for k,val in weights.items()if k<=7}=={0:1,5:21}
cert=json.loads((D/'results/memory217-disjoint.json').read_text());records=[]
for entry in cert['blocks']:
 extras=list(map(tuple,entry['extras']));cap=Counter({t:1 for t in v.targets});cap.update(extras)
 # Surplus is square-free here; all required capacities are one or two.
 domains={x:v.dom(x,next(t for t in extras if x in t)) for x in [5,6]};blocked=[]
 for j,(i,left) in enumerate(domains[5]):
  for k,(h,right) in enumerate(domains[6]):
   if {w for w in left if w[6]==h}!={w for w in right if w[5]==i}:continue
   union=left|right
   if len(union)>20:continue
   used=Counter()
   for w in union:used.update(v.cover[w])
   if any(n>cap[t]for t,n in used.items()):continue
   remaining=cap-used;slots=20-len(union)
   assert sum(remaining.values())>0
   if sum(remaining.values())>12*slots:
    blocked.append(dict(options=[j,k],reason='area',unfilled=sum(remaining.values()),slots=slots));continue
   # Every additional row must avoid both completed slices and fit all residual
   # capacities. Actual row identities, with direct Counter arithmetic only.
   allowed=[w for w,cs in v.cover.items()if w not in union and w[5]!=i and w[6]!=h and all(remaining[t]>=n for t,n in cs.items())]
   miss=next((t for t,n in remaining.items()if not any(t in v.cover[w]for w in allowed)),None)
   assert miss is not None,('requires a genuine completion search',extras,j,k)
   blocked.append(dict(options=[j,k],reason='unfillable target',target=miss,admissible_filler_rows=len(allowed)))
 assert len(blocked)==entry['certificate']['complete_joins']==entry['certificate']['fill_nodes']
 assert entry['certificate']['status']=='exhausted'
 records.append(dict(extras=extras,orbit_size=entry['orbit_size'],joins=blocked))
assert len(records)==56 and sum(x['orbit_size']for x in records)==2187
out=dict(classes=56,covered=2187,total_joins=sum(len(x['joins'])for x in records),binary_cocycle_weight_counts=weights,normalized_support_checks=supports,all_joins_have_immediate_obstructions=True,records=records)
(D/'results/memory217-disjoint-verify.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS',len(records),'classes',out['total_joins'],'blocked joins')
