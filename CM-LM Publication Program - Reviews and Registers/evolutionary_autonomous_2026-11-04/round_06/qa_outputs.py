"""Source-only preservation, exact reviewed delta, and receipt QA."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
from collections import Counter
import json,re,ast
H=Path(__file__).resolve().parent;B=H.parents[1]
def digest(p):return sha256(p.read_bytes()).hexdigest()
inputs=json.loads((H/'input_hashes.json').read_text(encoding='utf-8'))
for n,v in inputs.items():assert digest(B/n)==v,n
reviewhash='a0cc2dac93b620e87bd294d3a723e415a44209cfaefbfb66573c7f2622595a40'
assert digest(H/'reviewed_math_source.tex')==reviewhash
assert reviewhash in (H/'hostile_review.txt').read_text(encoding='utf-8').lower()
old=(H/'reviewed_math_source.tex').read_text(encoding='utf-8')
t=(H/'bounded_gap_note.tex').read_text(encoding='utf-8')
expected=old.replace(r'\pi_1F_{p_K}^{,t}(z_0)',r'r_t^{p_K}')
expected=expected.replace('The periodic path reaches a finite freeze of its first coordinate, so its','Here $r_t^{p_K}$ is the first coordinate after the length-$t$ periodic prefix.\nThe periodic path reaches a finite freeze of its first coordinate, so its')
no_appendix=t.split(r'\appendix',1)[0]+r'\begin{thebibliography}'+t.split(r'\begin{thebibliography}',1)[1]
assert no_appendix.rstrip()==expected.rstrip(),'Unregistered proof edit'
stack=[]
for action,env in re.findall(r'\\(begin|end)\{([^}]+)\}',t):
 if action=='begin':stack.append(env)
 else:assert stack and stack.pop()==env
assert not stack
labels=re.findall(r'\\label\{([^}]+)\}',t)
assert all(n==1 for n in Counter(labels).values())
assert set(re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',t))<=set(labels)
assert set(','.join(re.findall(r'\\cite\{([^}]+)\}',t)).split(','))<=set(re.findall(r'\\bibitem\{([^}]+)\}',t))
depth=0
for c in re.findall(r'(?<!\\)[{}]',t):
 depth+=1 if c=='{' else -1
 assert depth>=0
assert depth==0 and len(re.findall(r'(?<!\\)\$',t))%2==0
assert all(ord(c)>=32 or c in '\n\t' for c in t)
assert all(line==line.rstrip() for line in t.splitlines())
tree=ast.parse((H.parent/'round_04/revise_assembly.py').read_text(encoding='utf-8'))
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='readable')
env={'re':re};exec(compile(ast.Module(body=[fn],type_ignores=[]),'pure-converter','exec'),env)
text=env['readable'](t).replace('DELAY-SENSITIVE READOUT ROBUSTNESS IN A SWITCHED GRADED NETWORK','RECURRING PROTECTIVE SWITCHES IN THE FIXED GRADED NETWORK').replace('Version 2, 4 November 2026','Supplementary iteration 1 / round 06, 4 November 2026')
assert text==(H/'bounded_gap_note.txt').read_text(encoding='utf-8')
for url in re.findall(r'\\url\{([^}]+)\}',t):assert url in text
root=json.loads((H/'certified_results.json').read_text(encoding='utf-8'))
ind=json.loads((H/'independent_results.json').read_text(encoding='utf-8'))
num=json.loads((H/'independent_numerical_results.json').read_text(encoding='utf-8'))
assert root['status']==ind['status']==num['status']=='PASS'
assert root['assertions']==5112 and ind['total_assertions']==6738 and num['assertions']==1988
assert digest(H/'certified_checks.py')==num['root_code_sha256']
assert digest(H/'certified_results.json')==num['root_receipt_sha256']
for row in ind['checks']:assert digest(H/row['code'])==row['sha256']
for row in root['rows']:
 b=row['K_cubed_G_K']
 assert F(b['lower_decimal'])<=F(b['lower'])<=F(b['upper'])<=F(b['upper_decimal'])
 assert b['lower_decimal'] in t and b['upper_decimal'] in t
 assert F(row['G_K']['lower'])*row['K']**3==F(b['lower'])
 assert F(row['G_K']['upper'])*row['K']**3==F(b['upper'])
for n in ['ROUND_06_RECORD.txt','ADVERSARIAL_RESPONSE.txt','REPRODUCIBILITY.txt','SOURCES_AND_CLAIMS.txt','numerical_review.txt']:
 assert (H/n).stat().st_size>0
for p in H.glob('*.py'):compile(p.read_text(encoding='utf-8'),str(p),'exec')
qa={'status':'PASS','prior_files_unchanged':len(inputs),'reviewed_source_sha256':reviewhash,
    'proof_delta':'Notation clarification only; certified appendix added separately.',
    'matching_text':True,'source_static_checks':'PASS; no compilation/layout validation',
    'fresh_root_assertions':root['assertions'],'independent_exact_symbolic_assertions':ind['total_assertions'],
    'independent_numerical_assertions':num['assertions'],'total':13838,
    'limits':'Independent numerical replays cover K2/K10; largerK source reviewed. No novelty/formal proof claim.'}
(H/'qa_record.json').write_text(json.dumps(qa,indent=2)+'\n',encoding='utf-8')
manifest={str(p.relative_to(H)).replace('\\','/'):digest(p) for p in sorted(H.rglob('*')) if p.is_file() and p.name!='manifest.json'}
(H/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(json.dumps(qa,indent=2));print('Manifest files:',len(manifest))
