"""Verify a saved correct but suboptimal policy, using no optimizer."""
from pathlib import Path
import json
from policy_checker import verify
fixtures=json.loads((Path(__file__).resolve().parents[1]/'evidence/certificate_fixtures.json').read_text())
for name in ['address','zero_cost_unlock','valid_suboptimal']:
    case=next(c for c in fixtures['valid'] if c['name']==name)
    result=verify(case['model'],case['certificate'])
    print(json.dumps({'example':name,'valid':result['valid'],'costs':result['costs'],'optimality':result['optimality']}))
