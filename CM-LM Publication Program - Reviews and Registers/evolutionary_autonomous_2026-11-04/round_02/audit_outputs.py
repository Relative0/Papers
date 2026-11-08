"""Round-02 source/provenance QA. No Git, compilation, or external writes."""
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
for relative, expected in inputs.items():
    assert digest(BASE/relative) == expected, ('pre-round artifact changed', relative)

reviewed = HERE/'reviewed_math_source.tex'
review_hash = '1fdbf5d8f0a438d30e4d60b7a5a116aef9dee071d8623493aed668184f5aae8a'
assert digest(reviewed) == review_hash
assert review_hash in (HERE/'hostile_review.txt').read_text(encoding='utf-8')
tex = (HERE/'basin_note.tex').read_text(encoding='utf-8')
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

root = json.loads((HERE/'certified_results.json').read_text(encoding='utf-8'))
other = json.loads((HERE/'independent_round02_checks.json').read_text(encoding='utf-8'))
assert root['status'] == other['status'] == 'PASS'
exact_root = root['exact_freeze_example']['sharp_margin_fraction']
exact_other = other['examples'][1]['sharp_original_margin']
assert F(exact_root) == F(exact_other)
assert root['exact_freeze_example']['escape_step'] == other['examples'][1]['certificate_time'] == 6
assert root['fair_zero_witness']['beta_prefix_length'] == 12
for row in root['certified_boundary_brackets']:
    bounds = row['phi_bracket']
    assert F(bounds['upper_fraction'])-F(bounds['lower_fraction']) <= F(1, 100000)
    assert bounds['lower_decimal'] in tex and bounds['upper_decimal'] in tex
    assert F(bounds['lower_decimal']) <= F(bounds['lower_fraction'])
    assert F(bounds['upper_decimal']) >= F(bounds['upper_fraction'])
num, den = exact_root.split('/')
assert num in tex and den in tex

required = ('ROUND_02_RECORD.txt', 'ADVERSARIAL_RESPONSE.txt', 'PRIORITY_REVIEW.txt',
            'sources.json', 'independent_derivation.txt', 'hostile_review.txt')
for name in required:
    assert (HERE/name).stat().st_size > 0
for name in ('certified_checks.py', 'independent_round02_checks.py', 'audit_outputs.py'):
    compile((HERE/name).read_text(encoding='utf-8'), name, 'exec')

qa = {
    'date': '2026-11-04', 'status': 'PASS',
    'pre_round_files_preserved': len(inputs),
    'reviewed_mathematical_body_preserved': True,
    'reviewed_source_sha256': review_hash,
    'root_exact_interval_assertions': root['assertions'],
    'independent_exact_assertions': other['assertions'],
    'total_assertions': root['assertions']+other['assertions'],
    'independent_exact_margin_and_escape_agree': True,
    'certified_boundary_brackets': len(root['certified_boundary_brackets']),
    'boundary_bracket_tolerance_normalized_r': '1/100000',
    'tex_static_checks': 'Environment/brace/display nesting, dollar parity, label/reference resolution, control characters and whitespace passed. Appendix decimal bounds match exact receipts.',
    'compile_render': 'Not attempted; source only, as authorized. No denied compiler retry.',
    'git': 'No Git operations performed.',
    'review_scope': 'Independent AI derivation followed by actual-source hostile review; not external peer review or formal verification.',
    'novelty': 'Meaningful architecture-specific advance within this project; historical and matrix-theoretic novelty unestablished.',
}
(HERE/'qa_record.json').write_text(json.dumps(qa, indent=2)+'\n', encoding='utf-8')
manifest = {str(p.relative_to(HERE)).replace('\\','/'): digest(p)
            for p in sorted(HERE.rglob('*')) if p.is_file() and p.name != 'manifest.json'}
(HERE/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
print(json.dumps(qa, indent=2))
print('Manifest files:', len(manifest))
