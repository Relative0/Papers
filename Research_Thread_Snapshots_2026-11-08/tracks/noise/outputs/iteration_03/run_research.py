"""Bounded N=5 exact optimizations; no inherited code is executed."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,time
from fractions import Fraction as F
from optimizer import solve,encode

ROOT=Path(__file__).parent
results=[];start=time.perf_counter()
for mode in ('gate','gate_max','ppr','ppr_hc','free'):
    before=time.perf_counter()
    r=solve(5,F(1,50),mode=mode)
    r['label']={'gate':'HC-commit, all 19 carriers','gate_max':'HC-commit, maximal carriers only','ppr':'Original-prior PPR envelope','ppr_hc':'Original-prior PPR envelope plus HC','free':'Per-state episode risk only'}[mode]
    results.append(r)
    print(mode, r['objective'],float(r['objective']),'columns',r['columns'],'sec',time.perf_counter()-before,flush=True)
    (ROOT/'certificates.json').write_text(json.dumps(encode(results),indent=2)+'\n')
assert time.perf_counter()-start<300,'CPU exploration bound exceeded'
