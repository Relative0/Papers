"""Round-07 source/text integrity and independent-certificate cross-check."""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json
import re

P = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


prior = json.loads((P / 'PRIOR_HASHES.json').read_text())
for name, expected in prior.items():
    assert digest(P.parent / name) == expected, name
parent = json.loads((P / 'family_results.json').read_text())
reviewer = json.loads((P / 'review/independent_results.json').read_text())
assert parent['status'] == reviewer['status'] == 'PASS'
assert parent['script_sha256'] == digest(P / 'verify_family.py')
assert [v['n'] for v in parent['family']] == list(range(2, 13))
assert [v['n'] for v in reviewer['cyclic_construction']] == list(range(2, 13))
for p, r in zip(parent['family'], reviewer['cyclic_construction']):
    n = p['n']
    assert p['tree_count'] == r['number_of_trees'] == n
    assert p['zero_fiber_minimum'] == r['gamma'] == str(F(n + 2, 2*n*n))
    assert len(p['support']) == r['support_size'] == (2 if n == 2 else 2*n)
    assert p['full_zero_fiber_KKT_rows'] == r['zero_input_rows_checked'] == 2**n-2
    for key in ('deterministic_error', 'randomized_error', 'gap'):
        assert p[key] == r[key], (n, key)
for p, r in zip(parent['exhaustive_enumeration'], reviewer['all_shape_enumeration']):
    assert p['n'] == r['n']
    assert p['all_normalized_shapes'] == r['all_normalized_tree_shapes']
    assert p['correct_tree_realizations_counted'] == r['exact_tree_shapes']
    assert p['minimum_K'] == r['minimum_zero_leaves']
    assert p['maximum_adversarial_energy'] == r['maximum_extreme_witness_energy']

review = (P / 'review/FINAL_DRAFT_REVIEW.txt').read_text()
accepted_hashes = set(re.findall(r'\b[a-f0-9]{64}\b', review))
note_hash = digest(P / 'FAMILY_THEOREM.txt')
source_hash = digest(P / 'SOURCE_COMPARISON.txt')
assert note_hash in accepted_hashes, 'Final note does not match reviewed snapshot'
assert source_hash in accepted_hashes, 'Source comparison does not match reviewed snapshot'
assert digest(P / 'review/independent_check.py') in accepted_hashes
assert digest(P / 'review/independent_results.json') in accepted_hashes
assert 'ACCEPT' in review
summary = {'status': 'PASS', 'prior_artifacts_verified': len(prior),
           'reviewed_family_note_sha256': note_hash,
           'reviewed_source_comparison_sha256': source_hash,
           'parent_assertions': parent['assertions'],
           'tree_input_evaluations': parent['tree_input_evaluations'],
           'zero_fiber_KKT_rows': parent['full_zero_fiber_KKT_rows'],
           'independent_agreement_n': list(range(2, 13)),
           'small_n_correct_tree_counts': [p['correct_tree_realizations_counted']
                                          for p in parent['exhaustive_enumeration']],
           'scope': 'Current certificate consistency and earlier-file preservation; no generic earlier research rerun.'}
(P / 'package_validation.json').write_text(json.dumps(summary, indent=2) + '\n')
manifest = [{'path': str(path.relative_to(P)), 'sha256': digest(path),
             'bytes': path.stat().st_size}
            for path in sorted(P.rglob('*'))
            if path.is_file() and path.name != 'MANIFEST_SHA256.json']
(P / 'MANIFEST_SHA256.json').write_text(json.dumps(manifest, indent=2) + '\n')
for item in manifest:
    assert digest(P / item['path']) == item['sha256']
print(json.dumps(summary, indent=2))
print('Final files inventoried:', len(manifest))
