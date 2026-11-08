"""Round-03 source/provenance QA. No Git, TeX compilation, or external writes."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
from fractions import Fraction as F
import json
import re

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


inputs = json.loads((HERE/'input_hashes.json').read_text(encoding='utf-8'))
assert len(inputs) == 45
for relative, expected in inputs.items():
    assert digest(BASE/relative) == expected, ('pre-round artifact changed', relative)

reviewed = HERE/'reviewed_math_source.tex'
review_hash = '78375e4fcd035d9f644446fb7bdd3f9a732da21e12770ed6e44cb56444ad7b5d'
assert digest(reviewed) == review_hash
review = (HERE/'hostile_review.txt').read_text(encoding='utf-8')
assert review_hash in review
for name in ('certified_checks.py', 'reviewer_independent_checks.py'):
    assert digest(HERE/name) in review, ('reviewed verifier hash mismatch', name)
tex = (HERE/'delay_note.tex').read_text(encoding='utf-8')
reviewed_body = reviewed.read_text(encoding='utf-8').rsplit(r'\end{document}', 1)[0]
assert tex.startswith(reviewed_body), 'independently reviewed mathematical body changed'
assert all(ord(c) >= 32 or c in '\n\t' for c in tex), 'unexpected control character'

stack = []
for match in re.finditer(r'\\(begin|end)\{([^}]+)\}', tex):
    action, env = match.groups()
    if action == 'begin':
        stack.append(env)
    else:
        assert stack and stack.pop() == env, ('environment mismatch', env)
assert not stack
labels = re.findall(r'\\label\{([^}]+)\}', tex)
assert all(n == 1 for n in Counter(labels).values())
refs = re.findall(r'\\(?:eqref|ref)\{([^}]+)\}', tex)
assert set(refs) <= set(labels)
depth = 0
for match in re.finditer(r'(?<!\\)[{}]', tex):
    depth += 1 if match.group() == '{' else -1
    assert depth >= 0
assert depth == 0
display_stack = []
for token in re.findall(r'\\[\[\]()]', tex):
    if token in (r'\[', r'\('):
        display_stack.append(token)
    else:
        expected = r'\[' if token == r'\]' else r'\('
        assert display_stack and display_stack.pop() == expected
assert not display_stack
assert len(re.findall(r'(?<!\\)\$', tex)) % 2 == 0
assert all(line == line.rstrip() for line in tex.splitlines())
assert r'\texttt{reviewed\_math\_source.tex}' in tex

root = json.loads((HERE/'certified_results.json').read_text(encoding='utf-8'))
other = json.loads((HERE/'reviewer_independent_checks.json').read_text(encoding='utf-8'))
assert root['status'] == other['status'] == 'PASS'
assert root['assertions'] == sum(root['groups'].values()) == 226
assert other['assertions'] == sum(other['counts'].values()) == 910
assert root['directed_precision_bits'] == other['directed_interval_bits'] == 144
assert root['fixed_initial_state']['d0'] == '1/100'
assert len(root['fixed_orbit_enclosures']) == 4
assert [row['n'] for row in root['fixed_orbit_enclosures']] == [100, 1000, 10000, 100000]
for row in root['fixed_orbit_enclosures']:
    for key in ('d', 'n_d', 'n_squared_r', 'n_cubed_M'):
        b = row[key]
        lo, hi = F(b['lower_fraction']), F(b['upper_fraction'])
        assert 0 < lo <= hi
        assert F(b['lower_decimal']) <= lo <= hi <= F(b['upper_decimal'])
    b = row['n_cubed_M']
    assert b['lower_decimal'] in tex and b['upper_decimal'] in tex
assert len(other['examples']) == 4
for row in other['examples']:
    d = F(row['d'])
    lo, hi = F(row['original_margin_lower']), F(row['original_margin_upper'])
    assert 0 < F(row['critical_r_lower']) <= F(row['critical_r_upper'])
    assert 0 < lo <= hi and row['greedy_steps_after_kick'] > 0
    dlo, dhi = map(F, row['margin_decimal_outward'])
    assert dlo <= lo <= hi <= dhi
    dlo, dhi = map(F, row['M_over_d_cubed_decimal_outward'])
    assert dlo <= lo/d**3 <= hi/d**3 <= dhi
    assert dlo < F(125, 72) < dhi
root_code = (HERE/'certified_checks.py').read_text(encoding='utf-8')
assert re.search(r'dl\s*=\s*du\s*=\s*eta', root_code), 'exact rational seed required'

required = ('ROUND_03_RECORD.txt', 'ADVERSARIAL_RESPONSE.txt', 'PRIORITY_REVIEW.txt',
            'sources.json', 'reviewer_independent_derivation.txt', 'hostile_review.txt')
for name in required:
    assert (HERE/name).stat().st_size > 0
json.loads((HERE/'sources.json').read_text(encoding='utf-8'))
for name in ('certified_checks.py', 'reviewer_independent_checks.py', 'audit_outputs.py'):
    compile((HERE/name).read_text(encoding='utf-8'), name, 'exec')

qa = {
    'date': '2026-11-04', 'status': 'PASS',
    'pre_round_files_preserved': len(inputs),
    'reviewed_mathematical_body_preserved': True,
    'reviewed_source_sha256': review_hash,
    'verifier_hashes_match_actual_source_review': True,
    'root_exact_interval_assertions': root['assertions'],
    'independent_exact_interval_assertions': other['assertions'],
    'total_mathematical_check_assertions': root['assertions']+other['assertions'],
    'fixed_initial_orbit_enclosures': len(root['fixed_orbit_enclosures']),
    'independent_local_input_escape_enclosures': len(other['examples']),
    'numerical_initial_seed': 'Exact rational eta; directed rounding only after the first update.',
    'tex_static_checks': 'Environment/brace/display nesting, dollar parity, label/reference resolution, control characters and whitespace passed. Appendix decimal bounds match exact receipts and are outward rounded.',
    'compile_render': 'Not attempted; source only. No denied compiler retry.',
    'git': 'No Git operations performed.',
    'review_scope': 'Independent AI derivation followed by actual-source hostile review; not external peer review or formal verification.',
    'novelty': 'Architecture-specific quantitative advance; historical priority and matrix-algebra novelty unestablished.',
}
(HERE/'qa_record.json').write_text(json.dumps(qa, indent=2)+'\n', encoding='utf-8')
manifest = {str(p.relative_to(HERE)).replace('\\','/'): digest(p)
            for p in sorted(HERE.rglob('*')) if p.is_file() and p.name != 'manifest.json'}
(HERE/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
print(json.dumps(qa, indent=2))
print('Manifest files:', len(manifest))
