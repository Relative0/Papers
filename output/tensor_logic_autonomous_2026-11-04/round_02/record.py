from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, sys

here=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=here.parent/'round_01'
receipt=json.loads((old/'verification_receipt.json').read_text(encoding='utf-8'))
for name,value in receipt['files_sha256'].items():
    assert sha(old/name)==value, name
results=json.loads((here/'results.json').read_text(encoding='utf-8'))
assert results['status']=='PASS'
out={
 'round':2,'status':'complete; wait for tailored round 3',
 'utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,
 'command':'python output/tensor_logic_autonomous_2026-11-04/round_02/adaptive.py',
 'validation':{'main_enumeration_cases':300,'independent_review_cases':4096,
               'reviewer_additional_implementation_cases':100,
               'address_family_main_b':[1,2],'address_family_review_b':[0,1,2]},
 'review_resolution':['Retained full observed-outcome history for enablement.',
                     'Arbitrary chronology-sensitive protocols excluded.',
                     'Changed root-test wording to distinct optimal policies.',
                     'No CM runtime speedup or novel decision-tree result claimed.'],
 'source_mapping':[
  {'url':'https://arxiv.org/html/2602.21312v4','scope':'Full HTML abstract/introduction/definitions; fixed partial order differs from outcome-dependent gate.'},
  {'url':'https://arxiv.org/abs/1003.3967','scope':'Abstract and version5 correction note; no adaptive-submodularity assumption imported.'},
  {'url':'https://people.csail.mit.edu/rivest/pubs/HR76.pdf','scope':'Primary-paper search extract; direct PDF fetch timed out; no detailed theorem imported.'}],
 'files_sha256':{name:sha(here/name) for name in ['adaptive.py','results.json','RESEARCH_NOTE.txt','ADVERSARIAL_REVIEW.txt','record.py']},
 'preservation':'All round1 hashes match its receipt; writes confined to new round02.',
 'permissions':'No Git, external writes, paid compute, credential reads or production/security changes.',
 'instructions':'No local AGENTS.md found in current workspace scan; supplied user guidance retained.',
 'next_step':'Only after tailored round3: exact policy-certificate checker and deliberate invalid-certificate tests; same chat, GPT-6.1-sol high suitable for finite audit.'}
(here/'ROUND_RECORD_AND_RECEIPT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS: round2 recorded; round1 hashes unchanged.')
