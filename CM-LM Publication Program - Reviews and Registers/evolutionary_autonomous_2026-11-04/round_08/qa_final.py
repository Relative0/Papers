from pathlib import Path
from hashlib import sha256
from collections import Counter
from fractions import Fraction as F
import ast,json,re
H=Path(__file__).resolve().parent;B=H.parents[1]
def digest(p):return sha256(p.read_bytes()).hexdigest()
inputs=json.loads((H/'input_hashes.json').read_text(encoding='utf-8'))
for n,v in inputs.items():assert digest(B/n)==v,n
hashes=json.loads((H/'review_snapshot_hashes.json').read_text(encoding='utf-8'))
for n,v in hashes.items():assert digest(H/n)==v,n
tex=(H/'manuscript.tex').read_text(encoding='utf-8')
txt=(H/'manuscript.txt').read_text(encoding='utf-8')
assert all(ord(c)>=32 or c in '\n\t' for c in tex+txt)
stack=[]
for action,name in re.findall(r'\\(begin|end)\{([^}]+)\}',tex):
    if action=='begin':stack.append(name)
    else:assert stack and stack.pop()==name
assert not stack
labels=re.findall(r'\\label\{([^}]+)\}',tex)
assert all(v==1 for v in Counter(labels).values())
assert set(re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',tex))<=set(labels)
assert set(','.join(re.findall(r'\\cite\{([^}]+)\}',tex)).split(','))<=set(re.findall(r'\\bibitem\{([^}]+)\}',tex))
depth=0
for c in re.findall(r'(?<!\\)[{}]',tex):
    depth+=1 if c=='{' else -1
    assert depth>=0
assert depth==0 and len(re.findall(r'(?<!\\)\$',tex))%2==0
tree=ast.parse((H.parent/'round_04/revise_assembly.py').read_text(encoding='utf-8'))
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='readable')
env={'re':re};exec(compile(ast.Module(body=[fn],type_ignores=[]),'pure-converter','exec'),env)
expected=env['readable'](tex).replace('DELAY-SENSITIVE READOUT ROBUSTNESS IN A SWITCHED GRADED NETWORK','PROTECTIVE SWITCHING AND SHARP OBSERVATION MARGINS IN A TWO-NODE ORDINAL-SUM SYSTEM').replace('Version 2, 4 November 2026','Integrated manuscript, 4 November 2026')
assert txt==expected
for url in re.findall(r'\\url\{([^}]+)\}',tex):assert url in txt
bib=r'\begin{thebibliography}'+tex.split(r'\begin{thebibliography}',1)[1].split(r'\end{thebibliography}',1)[0]+r'\end{thebibliography}'+'\n'
assert bib==(H/'bibliography.tex').read_text(encoding='utf-8')
root=json.loads((H/'audit/certified_results.json').read_text(encoding='utf-8'))
assert root['status']=='PASS' and root['assertions']==111
assert root['code_sha256']==digest(H/'audit/targeted_checks.py')
assert len(root['critical_periodic_examples'])==3
for row in root['critical_periodic_examples']:
    for key in ['critical_bracket','G_2']:
        box=row[key]
        assert F(box['lower_decimal'])<=F(box['lower'])<=F(box['upper'])<=F(box['upper_decimal'])
    assert F(row['G_2']['lower'])>0
assert F(root['counterexample']['strict_cap_slack'])>0
for p in H.rglob('*.py'):compile(p.read_text(encoding='utf-8'),str(p),'exec')
for p in H.rglob('*.json'):json.loads(p.read_text(encoding='utf-8'))
review=(H/'independent_review.txt').read_text(encoding='utf-8')
for n,v in hashes.items():assert v in review,n
independent=json.loads((H/'independent_review_receipt.json').read_text(encoding='utf-8'))
assert independent['verdict']=='no unresolved substantive mathematical blocker found'
assert not independent['unresolved_issues'] and independent['full_read'] and independent['final_corrections_rechecked']
assert independent['reviewed_complete_artifacts_sha256']==hashes
assert independent['report_sha256']==digest(H/'independent_review.txt')
for name in ['REVIEW_RESPONSE.txt','THREE_TURN_OUTCOME.txt','CLAIM_SOURCE_REGISTER.txt','REPRODUCIBILITY.txt']:
    assert (H/name).stat().st_size>0
receipt={'status':'PASS','prior_files_unchanged':len(inputs),'final_reviewed_hashes':hashes,
         'matching_reading_copy':True,'matching_bibliography':True,'root_targeted_checks':111,
         'source_static_checks':'PASS','review_report':'independent_review.txt','independent_verdict':independent['verdict'],
         'limitations':'Source/text only; no compiler/render/layout/formal proof or historical-priority certification.'}
(H/'final_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
manifest={str(p.relative_to(H)).replace('\\','/'):digest(p) for p in sorted(H.rglob('*')) if p.is_file() and p.name!='manifest.json'}
(H/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt,indent=2));print('Manifest entries:',len(manifest))
