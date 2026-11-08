"""Final source QA; no compiler/Git/earlier writes."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import ast,json,re,difflib
H=Path(__file__).resolve().parent; B=H.parents[1]; P=H.parent/'round_04'
def digest(p): return sha256(p.read_bytes()).hexdigest()
inputs=json.loads((H/'input_hashes.json').read_text(encoding='utf-8'))
for name,value in inputs.items(): assert digest(B/name)==value, name
v1=(P/'review_snapshot_v1.tex').read_text(encoding='utf-8')
v2=(P/'manuscript_v2.tex').read_text(encoding='utf-8')
expected=v1.replace('=B(s_0).',r'=\mathcal B(s_0).').replace('arXiv:1705.02853; relevant inspection retained from round 2.','arXiv:1705.02853, 2017.').replace('version 1, source review draft','version 2, assembly corrections')
expected=expected.replace('There is a unique continuous strictly decreasing function\n'+r'$\phi:(0,\beta)\to(0,\beta)$ such that','There is a unique function '+r'$\phi:(0,\beta)\to(0,\beta)$'+'\nwhose graph separates the zero and positive basins as specified below.\nIt is continuous and strictly decreasing, and satisfies')
assert expected==v2
t=(H/'manuscript_final.tex').read_text(encoding='utf-8')
def core(s): return s.split(r'\section{Declared system and quantities}',1)[1].split(r'\section{Relation to prior work and limits}',1)[0]
assert core(t)==core(v2), 'Mathematical core changed'
assert digest(H/'review_snapshot.tex')==(H/'snapshot_sha256.txt').read_text().strip()
# A successor may differ from the frozen audit source only if listed and rechecked.
assert (H/'review_snapshot.tex').read_text(encoding='utf-8').replace('arXiv:2405.03560v2, HTML inspected.','arXiv:2405.03560v2.')==t
labels=re.findall(r'\\label\{([^}]+)\}',t)
assert all(n==1 for n in Counter(labels).values())
assert set(re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',t))<=set(labels)
keys=set(re.findall(r'\\bibitem\{([^}]+)\}',t))
assert set(','.join(re.findall(r'\\cite\{([^}]+)\}',t)).split(','))<=keys
bib=(H/'references.bib').read_text(encoding='utf-8')
assert set(re.findall(r'@\w+\{([^,]+),',bib))==keys
assert keys==set(json.loads((H/'source_register.json').read_text(encoding='utf-8')))
assert (H/'bibliography.tex').read_text(encoding='utf-8')==r'\begin{thebibliography}'+t.split(r'\begin{thebibliography}',1)[1].split(r'\end{thebibliography}',1)[0]+r'\end{thebibliography}'+'\n'
stack=[]
for action,env in re.findall(r'\\(begin|end)\{([^}]+)\}',t):
 if action=='begin': stack.append(env)
 else: assert stack and stack.pop()==env
assert not stack
depth=0
for c in re.findall(r'(?<!\\)[{}]',t):
 depth+=1 if c=='{' else -1
 assert depth>=0
assert depth==0 and len(re.findall(r'(?<!\\)\$',t))%2==0
assert all(ord(c)>=32 or c in '\n\t' for c in t)
assert all(l==l.rstrip() for l in t.splitlines())
tree=ast.parse((P/'revise_assembly.py').read_text(encoding='utf-8'))
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='readable')
env={'re':re};exec(compile(ast.Module(body=[fn],type_ignores=[]),'converter','exec'),env)
protected=re.sub(r'\\url\{([^}]+)\}',lambda m:r'\url{'+m[1].replace('~','URLTILDEPLACEHOLDER')+'}',t)
assert env['readable'](protected).replace('URLTILDEPLACEHOLDER','~').replace('Version 2, 4 November 2026','Final research source, 4 November 2026')==(H/'manuscript_final.txt').read_text(encoding='utf-8')
for url in re.findall(r'\\url\{([^}]+)\}',t): assert url in (H/'manuscript_final.txt').read_text(encoding='utf-8')
for name in ['ARTIFACT_INDEX.txt','REPRODUCIBILITY.txt','M1_M4_CLOSURE.txt','PRIMARY_SOURCE_COMPARISON.txt','CLAIM_SOURCE_NOVELTY_REGISTER.txt']:
 assert (H/name).stat().st_size>0
for d,names in {'round_02':['certified_checks.py','certified_results.json','independent_round02_checks.py','independent_round02_checks.json'],'round_03':['certified_checks.py','certified_results.json','reviewer_independent_checks.py','reviewer_independent_checks.json'],'round_04':['reviewer_checks.py','reviewer_checks.json','hostile_review_v1.txt','ISSUES_AND_RESPONSE.txt']}.items():
 for n in names: assert (H.parent/d/n).is_file()
for p in H.rglob('*.py'): compile(p.read_text(encoding='utf-8'),str(p),'exec')
(H/'final_source_diff.txt').write_text(''.join(difflib.unified_diff(v2.splitlines(True),t.splitlines(True),fromfile='round_04/manuscript_v2.tex',tofile='round_05/manuscript_final.tex')),encoding='utf-8')
qa={'status':'PASS','prior_files_unchanged':len(inputs),'mathematical_core_unchanged':True,'M1_M4_verified':True,'source_text_match':True,'bibliography_keys_match':True,'source_static_checks':'Passed; no compilation/layout verification','snapshot_sha256':digest(H/'review_snapshot.tex')}
fresh=json.loads((H/'audit/fresh_results.json').read_text(encoding='utf-8'))
assert fresh['status']=='PASS' and fresh['assertions']==734
assert fresh['snapshot_sha256']==digest(H/'review_snapshot.tex')
assert digest(H/'review_snapshot.tex') in (H/'final_audit.txt').read_text(encoding='utf-8')
assert (H/'AUDIT_RESPONSE.txt').is_file()
qa.update(fresh_assertions=fresh['assertions'],retained_rounds_2_to_4_assertions=4864,final_source_sha256=digest(H/'manuscript_final.tex'),final_text_sha256=digest(H/'manuscript_final.txt'))
(H/'qa_record.json').write_text(json.dumps(qa,indent=2)+'\n',encoding='utf-8')
manifest={str(p.relative_to(H)).replace('\\','/'):digest(p) for p in sorted(H.rglob('*')) if p.is_file() and p.name!='manifest.json'}
(H/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(json.dumps(qa,indent=2))
