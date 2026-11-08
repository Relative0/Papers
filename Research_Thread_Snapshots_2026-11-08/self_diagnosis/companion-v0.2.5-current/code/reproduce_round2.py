"""Stdlib reproduction of new certificates in a fresh isolated copy."""
from pathlib import Path
import argparse,json,shutil,subprocess,sys,hashlib
R=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);a=parser.parse_args()
out=a.out.resolve();assert out.is_relative_to(R) and not out.exists(),'Use a fresh directory under this edition root'
source=R/'evidence/round2/iterations'
shutil.copytree(source,out/'iterations',ignore=shutil.ignore_patterns('__pycache__','*.pyc','absolute-physical-readback.json'))
six=out/'iterations/06/reviews/deterministic-acquisition-independent'
seven=out/'iterations/07/reviews/safety-cost-independent'
expected=json.loads((six/'risk-cell-results.json').read_bytes())
programs=[six/'optimal_action_audit.py',six/'risk_cells.py',six/'physical_witness_check.py',six/'fraction_crosscheck.py',seven/'integer_support_check.py',seven/'physical_primal_check.py',out/'iterations/07/code/readback_safety_cost.py']
records=[]
for p in programs:
    result=subprocess.run([sys.executable,'-B',str(p)],capture_output=True,text=True,encoding='utf-8',errors='replace')
    records.append(dict(script=str(p.relative_to(out)),source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),exit_code=result.returncode,stdout=result.stdout,stderr=result.stderr))
    (out/'RUN-RESULT.json').write_text(json.dumps(dict(status='running' if result.returncode==0 else 'FAIL',runs=records),indent=2)+'\n')
    assert result.returncode==0,(str(p),result.stdout,result.stderr)
    print('PASS',p.name,flush=True)
actual=json.loads((six/'risk-cell-results.json').read_bytes())
cells=lambda d:{(tuple(x['base_numerators']),x['tied_records']) for x in d['cells']}
assert cells(expected)==cells(actual) and actual['feasible_target_cells']==0
cost=json.loads((out/'iterations/07/checks/absolute-physical-readback.json').read_bytes())
assert cost['status']=='PASS' and cost['uniform_expected_reads']=='55/24' and cost['physically_checked_DAGs']==7
report=dict(status='PASS',runs=records,risk_cells=8,feasible_full_minimax_equalizer_cells=0,cost='55/24 uniform expected reads',physical_readback='7 cost DAGs/448 potential-noise cases;8 acquisition graphs/512 cases; direct3policy192cases separately reproduced',not_run='Initial assertion-failing candidate and optional SciPy LP discovery are intentionally not reproduction checks; no historical broad suite, hardware or human review.')
(out/'RUN-RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'verification/new-reproduction-summary.json').write_text(json.dumps(report,indent=2)+'\n')
print('All7new certificate checks PASS')
