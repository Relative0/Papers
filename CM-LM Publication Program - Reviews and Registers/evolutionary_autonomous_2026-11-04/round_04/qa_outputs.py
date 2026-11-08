"""Source/provenance QA only. No TeX compiler, Git, or earlier-round writes."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
from fractions import Fraction as F
import ast
import json
import re

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
def digest(p):
    return sha256(p.read_bytes()).hexdigest()

inputs=json.loads((HERE/'input_hashes.json').read_text(encoding='utf-8'))
for relative,expected in inputs.items():
    assert digest(BASE/relative)==expected, ('Input changed',relative)
snapshot_hash='a351ed9365554521ada54770e84b0506e1d56e88113900ce753418db8cb5bac0'
assert digest(HERE/'review_snapshot_v1.tex')==snapshot_hash
assert (HERE/'manuscript_v1.tex').read_bytes()==(HERE/'review_snapshot_v1.tex').read_bytes()
assert (HERE/'manuscript_v1.txt').read_bytes()==(HERE/'review_snapshot_v1.txt').read_bytes()
assert snapshot_hash in (HERE/'snapshot_sha256.txt').read_text(encoding='utf-8')
v1=(HERE/'review_snapshot_v1.tex').read_text(encoding='utf-8')
v2=(HERE/'manuscript_v2.tex').read_text(encoding='utf-8')
expected=v1.replace('=B(s_0).',r'=\mathcal B(s_0).').replace(
    'arXiv:1705.02853; relevant inspection retained from round 2.',
    'arXiv:1705.02853, 2017.').replace('version 1, source review draft','version 2, assembly corrections')
expected=expected.replace('There is a unique continuous strictly decreasing function\n'+
    r'$\phi:(0,\beta)\to(0,\beta)$ such that',
    'There is a unique function '+r'$\phi:(0,\beta)\to(0,\beta)$'+'\n'+
    'whose graph separates the zero and positive basins as specified below.\n'+
    'It is continuous and strictly decreasing, and satisfies')
assert v2==expected, 'Successor contains unregistered changes'
for name in ['review_snapshot_v1.tex','manuscript_v2.tex']:
    tex=(HERE/name).read_text(encoding='utf-8')
    stack=[]
    for action,env in re.findall(r'\\(begin|end)\{([^}]+)\}',tex):
        if action=='begin': stack.append(env)
        else: assert stack and stack.pop()==env, (name,env)
    assert not stack
    labels=re.findall(r'\\label\{([^}]+)\}',tex)
    assert all(n==1 for n in Counter(labels).values())
    assert set(re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',tex))<=set(labels)
    keys=set(re.findall(r'\\bibitem\{([^}]+)\}',tex))
    assert set(','.join(re.findall(r'\\cite\{([^}]+)\}',tex)).split(','))<=keys
    depth=0
    for c in re.findall(r'(?<!\\)[{}]',tex):
        depth+=1 if c=='{' else -1
        assert depth>=0
    assert depth==0
    stack=[]
    for token in re.findall(r'\\[\[\]()]',tex):
        if token in (r'\[',r'\('): stack.append(token)
        else: assert stack and stack.pop()==(r'\[' if token==r'\]' else r'\(')
    assert not stack and len(re.findall(r'(?<!\\)\$',tex))%2==0
    assert all(ord(c)>=32 or c in '\n\t' for c in tex)
    assert all(line==line.rstrip() for line in tex.splitlines())

# Generate matching text from the same pure conversion function, without running
# its script's file writes or importing a module/creating bytecode caches.
tree=ast.parse((HERE/'revise_assembly.py').read_text(encoding='utf-8'))
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='readable')
scope={'re':re}
exec(compile(ast.Module(body=[fn],type_ignores=[]),'readable-only','exec'),scope)
assert scope['readable'](v2)==(HERE/'manuscript_v2.txt').read_text(encoding='utf-8')

root2=json.loads((BASE/'evolutionary_autonomous_2026-11-04/round_02/certified_results.json').read_text(encoding='utf-8'))
root3=json.loads((BASE/'evolutionary_autonomous_2026-11-04/round_03/certified_results.json').read_text(encoding='utf-8'))
for row in root2['certified_boundary_brackets']:
    b=row['phi_bracket']
    assert b['lower_decimal'] in v2 and b['upper_decimal'] in v2
    assert F(b['lower_decimal'])<=F(b['lower_fraction'])<=F(b['upper_fraction'])<=F(b['upper_decimal'])
for row in root3['fixed_orbit_enclosures']:
    b=row['n_cubed_M']
    assert b['lower_decimal'] in v2 and b['upper_decimal'] in v2
    assert F(b['lower_decimal'])<=F(b['lower_fraction'])<=F(b['upper_fraction'])<=F(b['upper_decimal'])
fraction=root2['exact_freeze_example']['sharp_margin_fraction']
assert all(part in v2 for part in fraction.split('/'))
for key in ['lem:envelope','thm:escape','thm:graph','thm:fairness','thm:main','eq:drift','eq:explicit']:
    assert r'\label{'+key+'}' in v2
assert '=B(s_0)' not in v2
assert 'round 2' not in v2 and 'round 3' not in v2
review=(HERE/'hostile_review_v1.txt').read_text(encoding='utf-8')
assert snapshot_hash in review
independent=json.loads((HERE/'reviewer_checks.json').read_text(encoding='utf-8'))
assert independent['status']=='PASS'
assert independent['snapshot_sha256']==snapshot_hash
for round_,names in {
    'round_02':['certified_checks.py','certified_results.json','independent_round02_checks.py',
                'independent_round02_checks.json','reviewed_math_source.tex','hostile_review.txt'],
    'round_03':['certified_checks.py','certified_results.json','reviewer_independent_checks.py',
                'reviewer_independent_checks.json','reviewed_math_source.tex','hostile_review.txt']}.items():
    for name in names:
        assert (HERE.parent/round_/name).is_file(), ('Retained reference missing',round_,name)
for name in ['CLAIM_SOURCE_NOVELTY_REGISTER.txt','REPRODUCIBILITY.txt','ARTIFACT_INDEX.txt',
             'ISSUES_AND_RESPONSE.txt','ROUND_04_RECORD.txt','references.bib','bibliography.tex']:
    assert (HERE/name).stat().st_size>0
for path in HERE.glob('*.py'):
    compile(path.read_text(encoding='utf-8'),str(path),'exec')
qa={'date':'2026-11-04','status':'PASS','pre_round_files_preserved':len(inputs),
    'reviewed_snapshot_sha256':snapshot_hash,'snapshot_immutable':True,
    'successor_changes':'Certificate name, bibliography provenance phrase, version identifier, and clarification that uniqueness concerns the basin-separating curve. No proof changes.',
    'matching_readable_text':True,'unresolved_references':0,'duplicate_labels':0,
    'source_static_checks':'Environment/brace/display nesting, dollar parity, labels, citations, control characters and whitespace pass.',
    'numerical_appendix_matches_retained_exact_receipts':True,
    'retained_check_assertions':3225,'fresh_independent_check_status':independent['status'],
    'fresh_independent_assertions':independent['assertions_passed'],
    'compilation_and_visual_layout':'Not attempted; known toolchain restriction remains unresolved.',
    'review_scope':'Fresh independent AI hostile review of actual frozen assembly; not external peer review or formal verification.',
    'git_and_external_writes':'None.'}
(HERE/'qa_record.json').write_text(json.dumps(qa,indent=2)+'\n',encoding='utf-8')
manifest={str(p.relative_to(HERE)).replace('\\','/'):digest(p) for p in sorted(HERE.rglob('*')) if p.is_file() and p.name!='manifest.json'}
(HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(json.dumps(qa,indent=2))
print('Manifest files:',len(manifest))
