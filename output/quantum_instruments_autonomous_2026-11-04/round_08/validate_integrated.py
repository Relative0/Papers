"""Targeted static/source-table checks; no compiler or old builder."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import hashlib,json,re,shutil,subprocess,sys
P=Path(__file__).resolve().parent
tex=(P/'manuscript.tex').read_text();txt=(P/'manuscript.txt').read_text()
labels=re.findall(r'\\label\{([^}]+)\}',tex)
refs=re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',tex)
assert len(labels)==len(set(labels)) and set(refs)<=set(labels)
meta=json.loads((P/'reference_metadata.json').read_text())
cites=set(re.findall(r'\\cite(?:\[[^\]]*\])?\{([^}]+)\}',tex))
assert cites=={r['key'] for r in meta}
stack=[]
for m in re.finditer(r'\\(begin|end)\{([^}]+)\}',tex):
    if m[1]=='begin':stack.append(m[2])
    else:assert stack.pop()==m[2]
assert not stack
depth=0
for i,c in enumerate(tex):
    if i and tex[i-1]=='\\':continue
    if c=='{':depth+=1
    if c=='}':depth-=1
    assert depth>=0
assert depth==0
assert 'Only $n$ cyclic' not in tex
assert r'\begin{pmatrix}' in txt and r'\end{pmatrix}' in txt
assert r'2-\frac1{n-1}' in tex and r'2-\frac{n+2}{n^2}' in tex
rows=re.findall(r'^([34])&([0-9, ]+)&\$1/([34])\$&\$([^$]+)\$&\$([^$]+)\$',tex,re.M)
assert len(rows)==2
evidence=[]
for ns,orders,den,det,ran in rows:
    n=int(ns);full=2**n-1
    parsed=[tuple(map(int,v.strip())) for v in orders.split(',')]
    assert len(parsed)==int(den)==n
    assert parsed==[tuple((r+j)%n for j in range(n)) for r in range(n)]
    support=sorted({1<<i for i in range(n)}|{full^(1<<i) for i in range(n)})
    maps=[];profiles=[]
    for order in parsed:
        groups={};mapping={}
        for x in range(full+1):
            path=[];b=(x>>order[0])&1
            for bit in order:
                v=(x>>bit)&1;path.append(v)
                if v!=b:break
            y=int(len(set(path))==1)
            assert y==int(x in (0,full))
            key=tuple(path);groups.setdefault((y,key),[]).append(x);mapping[x]=key
        assert [sum(y==v for y,k in groups) for v in (0,1)]==[2*(n-1),2]
        maps.append(mapping)
    q=F(1,len(support));lam=F(n+2,2*n*n)
    for x in range(1,full):
        value=sum((sum(q for s in support if m[s]==m[x]) for m in maps),F(0))/n
        cuts=sum(((x>>i)&1)!=((x>>((i+1)%n))&1) for i in range(n))
        assert value==F(n+cuts,2*n*n) and value>=lam
        if x in support:assert value==lam
    assert F(det)==2-F(1,n-1) and F(ran)==2-2*lam
    truth=[int(x in (0,full)) for x in range(full+1)]
    assert '['+','.join(map(str,truth))+']' in tex
    evidence.append({'n':n,'orders':parsed,'truth':truth,'input_tree_evaluations':n*2**n,
                     'deterministic':det,'randomized':ran,'zero_KKT_rows':full-1})
# Reproduce text in an isolated copy; never rewrites main source or reviewed text.
q=P/'verification/text_reproduction';q.mkdir(parents=True,exist_ok=True)
for name in ['manuscript.tex','prepare_text.py']:shutil.copy2(P/name,q/name)
subprocess.run([sys.executable,'-B',str(q/'prepare_text.py')],check=True,capture_output=True)
for name in ['manuscript.txt','references.bib','reference_metadata.json']:
    assert (P/name).read_bytes()==(q/name).read_bytes(),name
out={'status':'PASS','labels':len(labels),'resolved_references':len(refs),'bibliography_keys':len(cites),
     'actual_printed_examples':evidence,'source_text_reproduction':'byte-identical',
     'scope':'Static syntax and printed small examples; general proofs require mathematical audit.'}
(P/'validation_results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='actual_printed_examples'},indent=2))
