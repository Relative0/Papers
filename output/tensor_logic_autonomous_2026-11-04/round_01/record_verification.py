"""Record round-one artifacts without Git or changes to predecessor outputs."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    previous = ROOT / 'output/tensor_logic_bounded_feasibility_2026-11-04'
    old_receipt = json.loads((previous/'verification_receipt.json').read_text(encoding='utf-8'))
    predecessor = {}
    for name in ('feasibility.py','results.json','FEASIBILITY_ASSESSMENT.txt'):
        actual = digest(previous/name)
        assert actual == old_receipt['outputs'][name], f'Predecessor changed: {name}'
        predecessor[name] = actual
    result = json.loads((HERE/'results.json').read_text(encoding='utf-8'))
    assert result['status'] == 'PASS'
    review = (HERE/'ADVERSARIAL_REVIEW.txt').read_text(encoding='utf-8')
    assert '200' in review and 'IMPLEMENTATION' in review.upper()
    outputs = ['RESEARCH_NOTE.txt','ROUND_RECORD.txt','ADVERSARIAL_REVIEW.txt',
               'sensor_repair.py','results.json','record_verification.py']
    out = {
        'round':1,'requested_rounds_in_parent_program':5,
        'status':'complete; awaiting tailored round 2',
        'recorded_utc':datetime.now(timezone.utc).isoformat(),
        'python':sys.version,
        'command':'python output/tensor_logic_autonomous_2026-11-04/round_01/sensor_repair.py',
        'main_validation':result['validation'],
        'independent_review':{
            'agent':'sensor_adversarial_round1',
            'record':'ADVERSARIAL_REVIEW.txt',
            'result':'No material issue; main checks rerun and 200 extra random optimum checks passed.',
            'scope':'Separate AI review, not a human referee or formal proof assistant.'},
        'files_sha256':{name:digest(HERE/name) for name in outputs},
        'predecessor_sha256_verified_against_its_receipt':predecessor,
        'primary_sources':[
            {'url':'https://link.springer.com/article/10.1007/s00500-014-1554-8',
             'read':'Definitions 6-8; relative discernibility, inconsistent-table qualification'},
            {'url':'https://arxiv.org/pdf/1209.5601',
             'read':'Section 2.2 Definition 5, Problem 6; static additive test costs'},
            {'url':'https://people.eecs.berkeley.edu/~alanmi/publications/2010/tc10_sat.pdf',
             'read':'Sections 2.1.1 and 3.1, also inspected in predecessor'},
            {'url':'https://xinpl.github.io/papers/pldi14a.pdf',
             'read':'Abstract/introduction; Datalog CEGAR and optimization'},
            {'url':'https://epubs.siam.org/doi/10.1137/0906067',
             'read':'Publisher abstract checked by independent reviewer'},
            {'url':'https://ir.cwi.nl/pub/18037',
             'read':'Author institutional publication record; scanned PDF has no extracted text'},
            {'url':'https://inl.elsevierpure.com/en/publications/np-completeness-of-sensor-selection-problems-arising-in-partially/',
             'read':'Author institutional abstract; temporal sensor-selection hardness'},
            {'url':'https://jokane.net/pubs/RahSheOKa21.pdf',
             'read':'Abstract and Sections I-II; static sensor-selection versus activation'}],
        'boundaries':{
            'writes':'Only this new round_01 directory',
            'git':'No Git operation; status/diff intentionally not used under delegation prohibition',
            'external_writes_or_paid_compute':'None',
            'secrets_or_security_changes':'None',
            'next_round':'Not started; wait for tailored prompt'},
        'publication_decision':'No new substantive CM/LM-specific result established; no standalone draft.'}
    (HERE/'verification_receipt.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print('PASS: round 1 receipt saved, predecessor hashes unchanged, independent review present.')


if __name__ == '__main__':
    main()
