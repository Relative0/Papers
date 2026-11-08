"""Final integrity/static source check; --check is non-mutating."""
from pathlib import Path
import hashlib,json,re,difflib,sys
from datetime import datetime,timezone
H=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=json.loads((H/'PRIOR_SNAPSHOT.json').read_text())
for name,digest in prior.items():assert sha(H.parent/name)==digest,name
old=H.parent/'round_05'
for name,digest in json.loads((old/'ROUND_RECORD_AND_RECEIPT.json').read_text())['files_sha256'].items():assert sha(old/name)==digest,name
s=(H/'draft/main.tex').read_text(encoding='utf-8')
labels=re.findall(r'\\label\{([^}]+)\}',s)
assert len(labels)==len(set(labels))
assert set(re.findall(r'\\ref\{([^}]+)\}',s))<=set(labels)
bibs=set(re.findall(r'\\bibitem\{([^}]+)\}',s))
assert {k for g in re.findall(r'\\cite(?:\[[^]]*\])?\{([^}]+)\}',s) for k in g.split(',')}<=bibs
stack=[]
for what,env in re.findall(r'\\(begin|end)\{([^}]+)\}',s):
    if what=='begin':stack.append(env)
    else:assert stack.pop()==env,env
assert not stack
assert s.count(r'\[')==s.count(r'\]')
assert r'(b-r)+2^r \ge b+1' in s
assert r'\sum_xp(x)C_T(x)\ge(b+1)\sum_xp(x)=b+1' in s
before=(old/'draft/main.tex').read_text(encoding='utf-8')
delta=''.join(difflib.unified_diff(before.splitlines(True),s.splitlines(True),fromfile='round_05/draft/main.tex',tofile='round_06/draft/main.tex'))
assert delta==(H/'SOURCE_DELTA.diff').read_text(encoding='utf-8')
for p in H.rglob('*.py'):compile(p.read_text(encoding='utf-8'),str(p),'exec')
assert (H/'audit/SKEPTICAL_REVIEW.txt').exists()
receipt=H/'ROUND_RECORD_AND_RECEIPT.json'
if '--check' in sys.argv:
    for name,digest in json.loads(receipt.read_text())['files_sha256'].items():assert sha(H/name)==digest,name
    print('PASS: prior/final hashes, exact delta, labels/citations, TeX environments and Python syntax; no compiler run.')
else:
    result={'round':6,'supplementary_iteration':1,'supplementary_maximum':3,'status':'complete; stop recommended; awaiting tailored follow-up','utc':datetime.now(timezone.utc).isoformat(),'result':'All-input certificate bound b+1 gives exact expected optimum for every prior on the full cube.','provenance':'Public CM source hash identical to cited local source.','prior_files_preserved':len(prior),'source_labels':len(labels),'bibliography_entries':len(bibs),'evidence':'Proof plus newly retained independent partial-assignment/path checks and skeptical AI review; no novelty/human/formal verification claim.','latex_compiled':False,'writes':'round_06 only; no Git/publication/outreach/credentials/security/paid compute/production changes','files_sha256':{str(p.relative_to(H)).replace('\\','/'):sha(p) for p in H.rglob('*') if p.is_file() and p!=receipt and '__pycache__' not in p.parts}}
    receipt.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('PASS: round06 recorded; prior rounds unchanged; source/text only.')
