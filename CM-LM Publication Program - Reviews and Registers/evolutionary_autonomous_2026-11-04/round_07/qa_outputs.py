"""Final source-only review, preservation and provenance checks."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
from collections import Counter
import ast,json,re

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
def digest(p):return sha256(p.read_bytes()).hexdigest()
inputs=json.loads((HERE/'input_hashes.json').read_text(encoding='utf-8'))
for name,value in inputs.items():assert digest(BASE/name)==value,name
assert len(inputs)==133

review=json.loads((HERE/'actual_note_hostile_review_v1.json').read_text(encoding='utf-8'))
reviewhash=review['reviewed_source_sha256']
assert review['verdict']=='PASS' and not review['required_corrections']
assert digest(HERE/'parameter_note.tex')==reviewhash
report=(HERE/review['report']).read_text(encoding='utf-8')
assert reviewhash in report.lower()
assert '123' in (HERE/'independent_skeptic_receipt.txt').read_text(encoding='utf-8')

tex=(HERE/'parameter_note.tex').read_text(encoding='utf-8')
stack=[]
for action,env in re.findall(r'\\(begin|end)\{([^}]+)\}',tex):
    if action=='begin':stack.append(env)
    else:assert stack and stack.pop()==env
assert not stack
labels=re.findall(r'\\label\{([^}]+)\}',tex)
assert all(n==1 for n in Counter(labels).values())
assert set(re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',tex))<=set(labels)
assert set(','.join(re.findall(r'\\cite\{([^}]+)\}',tex)).split(','))<=set(re.findall(r'\\bibitem\{([^}]+)\}',tex))
depth=0
for char in re.findall(r'(?<!\\)[{}]',tex):
    depth+=1 if char=='{' else -1
    assert depth>=0
assert depth==0 and len(re.findall(r'(?<!\\)\$',tex))%2==0
assert all(ord(char)>=32 or char in '\n\t' for char in tex)
assert all(line==line.rstrip() for line in tex.splitlines())

# Execute only the pure conversion functions, never the packaging writes.
tree=ast.parse((HERE/'package_outputs.py').read_text(encoding='utf-8'))
fns=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
env={'HERE':HERE,'ast':ast,'re':re}
exec(compile(ast.Module(body=fns,type_ignores=[]),'pure-packaging-functions','exec'),env)
text=(HERE/'parameter_note.txt').read_text(encoding='utf-8')
assert text==env['readable'](tex)
for url in re.findall(r'\\url\{([^}]+)\}',tex):assert url in text

result=json.loads((HERE/'certified_results.json').read_text(encoding='utf-8'))
assert result['status']=='PASS'
assert result['code_sha256']==digest(HERE/'certified_checks.py')
assert result['assertions']==sum(result['assertions_by_group'].values())==14693
assert len(result['critical_periodic_examples'])==5
for row in result['critical_periodic_examples']:
    assert F(row['h'])==1-F(row['beta'])
    assert F(row['beta'])/2<=F(row['alpha'])<F(row['beta'])<1
    for key in ('G_2','critical_bracket'):
        box=row[key]
        assert F(box['lower_decimal'])<=F(box['lower'])<=F(box['upper'])<=F(box['upper_decimal'])
    assert F(row['G_2']['lower'])>0 and row['updates_to_certified_freeze']>0
ob=result['counterexample']
assert ob['upper_beta_crossing_updates']==23 and ob['alpha_beta_pairs']==15
assert F(ob['strict_cap_slack'])>0 and F(ob['quoted_80bit_cap_slack'])>0
assert env['examples'](result)==(HERE/'PARAMETER_EXAMPLES.txt').read_text(encoding='utf-8')

for name in ['ROUND_07_RECORD.txt','SOURCES_AND_CLAIMS.txt','ADVERSARIAL_RESPONSE.txt','REPRODUCIBILITY.txt','ARTIFACT_INDEX.txt']:
    assert (HERE/name).stat().st_size>0
for p in HERE.glob('*.py'):compile(p.read_text(encoding='utf-8'),str(p),'exec')
for p in HERE.glob('*.json'):json.loads(p.read_text(encoding='utf-8'))

qa={'status':'PASS','prior_files_unchanged':len(inputs),'reviewed_source_sha256':reviewhash,
    'proof_delta_since_review':'None','matching_text':True,'example_table_matches_exact_receipt':True,
    'source_static_checks':'PASS; no LaTeX compilation or PDF/layout verification',
    'root_assertions':result['assertions'],'root_groups':result['assertions_by_group'],
    'independent_assertions':123,'independent_actual_source_verdict':review['verdict'],
    'limitations':'No formal proof certification or historical-priority claim. Five positive numerical examples not separately independently audited; obstruction independently derived and checked.'}
(HERE/'qa_record.json').write_text(json.dumps(qa,indent=2)+'\n',encoding='utf-8')
manifest={str(p.relative_to(HERE)).replace('\\','/'):digest(p) for p in sorted(HERE.rglob('*')) if p.is_file() and p.name!='manifest.json'}
(HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(json.dumps(qa,indent=2))
print('Manifest files:',len(manifest))
