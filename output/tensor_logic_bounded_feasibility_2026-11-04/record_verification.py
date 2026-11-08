"""Record hashes, evidence scope and source provenance after a successful run."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    results = json.loads((HERE / 'results.json').read_text(encoding='utf-8'))
    assert results['status'] == 'PASS'
    register = json.loads((ROOT / 'output/tensor_logic_comparison_2026-11-03/source_register.json').read_text(encoding='utf-8'))
    sources = {}
    for key in ('TL', 'CL', 'CO', 'OR'):
        source = register['sources'][key]
        path = Path(source['path'])
        actual = digest(path)
        sources[key] = {'path':str(path), 'sha256':actual,
                        'matches_prior_register':actual == source['sha256']}
        assert sources[key]['matches_prior_register'], f'Concurrent source change: {key}'
    additional = [
        'Guarded Boolean Dispatch (Methods Note)/RESEARCH_BRIEFS/CERTIFIED_GUARD_SYNTHESIS.md',
        'ProLT Observation Refinement (Research Direction)/OBSERVATION_DESIGN_AND_SAFE_REFINEMENT/RESEARCH_BRIEF.md',
        'LM-Modal Bridge (Technical Companion)/RESEARCH_VIABILITY_REVIEW_2026-09-26/RESEARCH_ASSESSMENT.md']
    for relative in additional:
        sources[relative] = {'path':str(ROOT/relative), 'sha256':digest(ROOT/relative)}
    files = ['feasibility.py','results.json','FEASIBILITY_ASSESSMENT.txt','record_verification.py']
    receipt = {
        'recorded_utc':datetime.now(timezone.utc).isoformat(),
        'python':sys.version,
        'command':'python output/tensor_logic_bounded_feasibility_2026-11-04/feasibility.py',
        'result':results['status'],
        'outputs':{name:digest(HERE/name) for name in files},
        'local_sources':sources,
        'primary_web_sources':[
            {'url':'https://people.eecs.berkeley.edu/~alanmi/publications/2010/tc10_sat.pdf',
             'scope':'Sections 2.1.1, 3.1; Proposition 1, Theorem 3, Corollary 1'},
            {'url':'https://www.cs.cmu.edu/~bryant/pubdir/ieeetc86.pdf',
             'scope':'Canonical representation, Apply bound, equality and satisfiability'},
            {'url':'https://arxiv.org/pdf/cs/0612120',
             'scope':'Forward completeness, strong preservation, partition refinement, Sections 2-4'},
            {'url':'https://xinpl.github.io/papers/pldi14a.pdf',
             'scope':'Abstract and introduction; Datalog CEGAR and refinement optimization'},
            {'url':'https://www.cs.rice.edu/~lm30/RSynth/CAV2016.pdf',
             'scope':'Abstract and introduction; Boolean functional synthesis'},
            {'url':'https://arxiv.org/abs/2202.02138',
             'scope':'Gauge antecedent, also inspected in preceding investigation'}],
        'worktree_review':{
            'tracked_diff':'Unchanged five unrelated Finite Jet files, 179 insertions, 143 deletions.',
            'concurrent_untracked':'EVOLUTIONARY_PROOF_PILOT_2026-11-04 appeared during this run; untouched.',
            'our_writes':'Only this new output subdirectory. No commit or publication.'},
        'limits':[
            'No learned numeric encoder or full Tensor Logic runtime verified.',
            'No independent proof-assistant or proof-object checker.',
            'No runtime speedup claim; symbolic example deliberately has low support.',
            'Literature check targeted direct antecedents, not exhaustive priority certification.'
        ]}
    (HERE/'verification_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print('PASS: receipt written; TL/CL/CO/OR source hashes match prior register.')


if __name__ == '__main__':
    main()
