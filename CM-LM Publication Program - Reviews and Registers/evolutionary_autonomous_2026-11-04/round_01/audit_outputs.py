"""Source-preservation and static artifact checks; no Git or LaTeX invocation."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json
import re

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parents[1] / 'EVOLUTIONARY_PROOF_PILOT_2026-11-04'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


hashes = json.loads((HERE/'input_hashes.json').read_text(encoding='utf-8'))
for name, expected in hashes.items():
    assert digest(ORIGINAL/name) == expected, ('original changed', name)
    assert digest(HERE/'frozen_inputs'/name) == expected, ('frozen copy changed', name)
assert digest(HERE/'reproduction'/'verify.py') == hashes['verify.py']

original_receipt = json.loads((HERE/'frozen_inputs'/'verification_results.json').read_text(encoding='utf-8'))
reproduction = json.loads((HERE/'reproduction'/'verification_results.json').read_text(encoding='utf-8'))
assert original_receipt == reproduction, 'original verification receipt did not reproduce'
new_checks = json.loads((HERE/'round_01_checks.json').read_text(encoding='utf-8'))
assert reproduction['status'] == new_checks['status'] == 'PASS'

tex = (HERE/'successor_note.tex').read_text(encoding='utf-8')
stack = []
for match in re.finditer(r'\\(begin|end)\{([^}]+)\}', tex):
    kind, env = match.groups()
    if kind == 'begin':
        stack.append(env)
    else:
        assert stack and stack.pop() == env, ('environment mismatch', env)
assert not stack, stack

labels = re.findall(r'\\label\{([^}]+)\}', tex)
assert all(n == 1 for n in Counter(labels).values()), 'duplicate label'
refs = re.findall(r'\\(?:eqref|ref)\{([^}]+)\}', tex)
assert set(refs) <= set(labels), ('unresolved refs', set(refs)-set(labels))
depth = 0
for match in re.finditer(r'(?<!\\)[{}]', tex):
    depth += 1 if match.group() == '{' else -1
    assert depth >= 0, 'unmatched closing brace'
assert depth == 0, 'unmatched opening brace'
assert all(line == line.rstrip() for line in tex.splitlines()), 'trailing whitespace'
assert 'normalized margin $r(\\varphi)\\ge m^L$' in tex
assert '$|\\varphi-c|\\ge m^L/2$' in tex
assert 'decreases by at least $\\eta$ until zero' not in tex
assert 'Every fair scalar switched self-conjunction trajectory' in tex
assert 'not necessarily for any particular fixed network' in tex
assert 'No independent referee or formal proof assistant was used' not in tex

required = ('hostile_proof_review.txt', 'ADVERSARIAL_RESPONSE.txt',
            'NOVELTY_MATRIX.txt', 'sources.json', 'ROUND_01_RECORD.txt')
for name in required:
    assert (HERE/name).stat().st_size > 0

qa = {
    'date': '2026-11-04',
    'status': 'PASS',
    'frozen_original_files_preserved': len(hashes),
    'original_receipt_reproduced_exactly': True,
    'original_assertions': reproduction['assertions'],
    'new_boundary_assertions': new_checks['assertions'],
    'total_exact_assertions': reproduction['assertions']+new_checks['assertions'],
    'tex_static_checks': 'Balanced environment nesting and braces; unique labels; resolved references; no trailing whitespace; required repairs present.',
    'compilation': 'Not attempted in this round; prior pilot records pre-compilation MiKTeX failure and denied Tectonic access. No rendered/visually verified PDF delivered.',
    'independent_review': 'Actual frozen proofs inspected by an independent AI reviewer; no blocking central mathematical error found. Not external peer review or formal verification.',
    'git': 'No Git operations performed in this round, as requested.',
    'novelty': 'Substantive standalone novelty unsupported; classical common-fixed-point reduction documented.',
}
(HERE/'qa_record.json').write_text(json.dumps(qa, indent=2)+'\n', encoding='utf-8')
manifest = {str(p.relative_to(HERE)).replace('\\', '/'): digest(p)
            for p in sorted(HERE.rglob('*'))
            if p.is_file() and p.name != 'manifest.json'}
(HERE/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
print(json.dumps(qa, indent=2))
print('Manifest files:', len(manifest))
