from pathlib import Path
import re,json,hashlib,itertools
R=Path(__file__).resolve().parents[1]
B=R.parent
OLD=B/'companion-manuscript-v0.2.4-2026-11-07'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
results={}
for kind in ['theorem','proposition','corollary','proof']:
 a=[];b=[]
 for p in sorted((OLD/'paper').glob('*.tex')):
  pattern=r'\\begin\{'+kind+r'\}.*?\\end\{'+kind+r'\}'
  aa=re.findall(pattern,p.read_text(encoding='utf-8'),re.S)
  bb=re.findall(pattern,(R/'paper'/p.name).read_text(encoding='utf-8'),re.S)
  assert aa==bb,p
  a+=aa;b+=bb
 results[kind]=len(a)
assert sum(results[k] for k in ['theorem','proposition','corollary'])==22
matrix=json.loads((B/'theorem-model-comparison-v024-2026-11-07/comparison-matrix.json').read_text())
new=(R/'paper/K_model_comparison.tex').read_text(encoding='utf-8')
for row in matrix['numbered']:assert '\\ref{'+row['label']+'}' in new
# Rerun the finite model mapping from the dated comparison, retaining its exact source.
prior=B/'theorem-model-comparison-v024-2026-11-07/verify_and_package.py'
s=prior.read_text(encoding='utf-8')
model=s[s.index('states=list(itertools.product'):s.index('# Assemble a readable report')]
def save(name,value):
 (R/'verification'/name).write_text(json.dumps(value,indent=2)+'\n')
exec(compile(model,'dated_comparison_model_section','exec'),globals())
save('integration-check.json',{'status':'pass','unchanged_environments':results,'numbered_results_covered':22,'finite_model_mapping':'rerun: pass','model_check_source':str(prior),'model_check_source_sha256':digest(prior),'limits':'Bounded integration checks; full inherited noisy/minimax/cell/frontier certificate suites not rerun; no human review.'})
print(json.dumps(results))
