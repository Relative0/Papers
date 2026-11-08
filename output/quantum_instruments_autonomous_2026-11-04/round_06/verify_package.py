"""Read-only prior preservation checks, then write only this round's inventory."""
from pathlib import Path
import hashlib
import json
import re

P = Path(__file__).resolve().parent


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


prior = json.loads((P.parent / 'round_05/PRIOR_HASHES.json').read_text())
checked = []
for name, expected in prior.items():
    path = P.parent / name
    assert digest(path) == expected, name
    checked.append(str(path.relative_to(P.parent)))
round5 = json.loads((P.parent / 'round_05/MANIFEST_SHA256.json').read_text())
for item in round5:
    path = P.parent / 'round_05' / item['path']
    assert digest(path) == item['sha256'], str(path)
    assert path.stat().st_size == item['bytes'], str(path)
    checked.append(str(path.relative_to(P.parent)))

review = (P / 'review/FINAL_DRAFT_REVIEW.txt').read_text()
reviewed = re.search(r'SHA-256: ([a-f0-9]{64})', review).group(1)
assert digest(P / 'THEOREM_NOTE.txt') == reviewed
parent = json.loads((P / 'exact_results.json').read_text())
independent = json.loads((P / 'review/exact_separation_results.json').read_text())
assert parent['status'] == independent['status'] == 'PASS'
assert parent['assertions'] == 161
assert parent['script_sha256'] == digest(P / 'verify_exact.py')
assert parent['deterministic_optimum'] == '3/2'
assert parent['randomized_optimum'] == '13/9'
assert parent['strict_gap'] == '1/18'
assert independent['all_function_independent_tree_shapes'] == 244
assert independent['correct_tree_realizations'] == 48
source = json.loads((P / 'external_claim_pinned_verification.json').read_text())
assert source['matches_saved_snapshot'] is True
assert digest(P / 'UNVERIFIED_EXTERNAL_CLAIM.tex') == source['sha256']
data = {'status': 'PASS', 'prior_artifacts_verified': len(checked),
        'rounds_01_to_04': len(prior), 'round_05_manifest_entries': len(round5),
        'reviewed_note_sha256': reviewed, 'parent_exact_assertions': 161,
        'independent_tree_shapes': 244, 'independent_correct_trees': 48,
        'external_source_pinned_hash_matches': True,
        'prior_paths': checked,
        'scope': 'Integrity and consistency, not a rerun of earlier mathematical research.'}
(P / 'package_validation.json').write_text(json.dumps(data, indent=2) + '\n')
manifest = [{'path': str(path.relative_to(P)), 'sha256': digest(path),
             'bytes': path.stat().st_size}
            for path in sorted(P.rglob('*'))
            if path.is_file() and path.name != 'MANIFEST_SHA256.json']
(P / 'MANIFEST_SHA256.json').write_text(json.dumps(manifest, indent=2) + '\n')
for item in manifest:
    assert digest(P / item['path']) == item['sha256']
print(json.dumps({k: v for k, v in data.items() if k != 'prior_paths'}, indent=2))
print('Final package files inventoried:', len(manifest))
