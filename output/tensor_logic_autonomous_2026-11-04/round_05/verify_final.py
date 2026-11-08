"""Read-only final checks; fixture reproduction writes only in a temporary copy."""
from pathlib import Path
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
import ast,hashlib,json,re,shutil,subprocess,sys,tempfile
H=Path(__file__).resolve().parent
P=H.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def run():
    prior=json.loads((H/'PRIOR_SNAPSHOT.json').read_text())
    for name,digest in prior.items():assert sha(P/name)==digest,name
    for i,receipt in [(1,'verification_receipt.json'),(2,'ROUND_RECORD_AND_RECEIPT.json'),(3,'ROUND_RECORD_AND_RECEIPT.json')]:
        d=P/f'round_{i:02d}'
        for name,digest in json.loads((d/receipt).read_text())['files_sha256'].items():
            assert sha(d/name)==digest,(i,name)
    sources=json.loads((H/'SOURCE_REGISTER.json').read_text())['local_sources']
    for key in ('TL','CL','CO','OR'):
        assert sha(Path(sources[key]['path']))==sources[key]['sha256'],key
    for path in H.rglob('*.py'):
        compile(path.read_text(encoding='utf-8'),str(path),'exec')
    s=(H/'draft/main.tex').read_text(encoding='utf-8')
    labels=re.findall(r'\\label\{([^}]+)\}',s)
    assert len(labels)==len(set(labels))
    assert set(re.findall(r'\\ref\{([^}]+)\}',s))<=set(labels)
    bib=set(re.findall(r'\\bibitem\{([^}]+)\}',s))
    assert {c for g in re.findall(r'\\cite\{([^}]+)\}',s) for c in g.split(',')}<=bib
    assert 'prices, prior $p$ and legal-action rules' in s
    for join in ['states2','states0','cost1','equals1','returned1','Python3','12July','cost3','is2']:
        assert join not in s,join
    for name in ['policy_checker.py','test_certificates.py','certificate_fixtures.json','certificate_results.json']:
        assert sha(H/name)==sha(P/'round_04'/name),name
    tree=ast.parse((H/'policy_checker.py').read_text())
    imports=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):imports.extend(x.name for x in node.names)
        if isinstance(node,ast.ImportFrom):imports.append(node.module)
    assert set(imports)=={'fractions','hashlib','json'},imports
    with tempfile.TemporaryDirectory(prefix='tl-final-') as tmp:
        t=Path(tmp)
        for name in ['policy_checker.py','test_certificates.py']:shutil.copyfile(H/name,t/name)
        done=subprocess.run([sys.executable,'-B',str(t/'test_certificates.py')],capture_output=True,text=True,check=True)
        counts=json.loads(done.stdout)
        assert counts=={'status':'PASS','valid_cases':5,'corruptions_rejected':19},counts
        for name in ['certificate_fixtures.json','certificate_results.json']:
            assert (t/name).read_bytes()==(H/name).read_bytes(),name
    # New independent tiny tree enumeration for the R5 prior counterexample.
    states=list(product((0,1),repeat=2))
    target=[x[0]&x[1] for x in states]
    def optimum(weights):
        @lru_cache(None)
        def cost(B,unused):
            if len({target[x] for x in B})<=1:return Q(0)
            return min(sum(weights[x] for x in B)+sum(cost(tuple(x for x in B if states[x][j]==v),tuple(k for k in unused if k!=j)) for v in (0,1)) for j in unused)
        return cost(tuple(range(4)),(0,1))
    priors=[(Q(1),Q(0),Q(0),Q(0)),(Q(0),Q(0),Q(0),Q(1))]
    assert [optimum(p) for p in priors]==[1,2]
    receipt=H/'ROUND_RECORD_AND_RECEIPT.json'
    if receipt.exists():
        for name,digest in json.loads(receipt.read_text())['files_sha256'].items():assert sha(H/name)==digest,name
    return {'status':'PASS','valid_cases':5,'corruptions_rejected':19,'fixture_reproduction':'byte-identical, disposable copy','optimizer_imports':False,'checker_imports':imports,'fixed_prior_AND_expected':['1','2'],'unique_labels':len(labels),'bibliography_entries':len(bib),'prior_files_unchanged':len(prior),'local_sources_unchanged':['TL','CL','CO','OR'],'python_sources_parse':True,'latex_compile_attempted':False}

if __name__=='__main__':print(json.dumps(run(),indent=2))
