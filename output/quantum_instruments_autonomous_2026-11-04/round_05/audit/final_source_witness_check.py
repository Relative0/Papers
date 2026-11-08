from pathlib import Path
import re,json,hashlib
from fractions import Fraction
p=Path(__file__).resolve().parent.parent
t=(p/'manuscript.tex').read_text(encoding='utf-8'); txt=(p/'manuscript.txt').read_text(encoding='utf-8'); w=(p/'witness_tables.tex').read_text(encoding='utf-8')
fset={4,6,8,10,14,17,18,19,20,22,24,25,30,31}
rows=re.findall(r'^(\d+) & ([01]{5}) & ([01])',w,re.M)
assert len(rows)==32
assert {int(x) for x,b,y in rows if y=='1'}==fset
assert all(int(x)==int(b,2) for x,b,y in rows)
results={}
for d in (4,5):
    block=w.split('\\subsection*{Budget '+str(d)+' attaining tree}',1)[1].split('\\bottomrule',1)[0]
    leaves=[]
    for path,y in re.findall(r'^\$(.*?)\$ & ([01])',block,re.M):
        cs=[(int(i),int(b)) for i,b in re.findall(r'x_\{(\d+)\}=([01])',path)]
        assert len(cs)==len(set(i for i,b in cs))
        leaves.append((cs,int(y)))
    next_at={}
    for cs,y in leaves:
        for k,(i,b) in enumerate(cs):
            prefix=tuple(cs[:k]); assert prefix not in next_at or next_at[prefix]==i;next_at[prefix]=i
    for x in range(32):
        assert [y for cs,y in leaves if all((x>>i)&1==b for i,b in cs)]==[int(x in fset)]
    profile=[sum(y==j for cs,y in leaves) for j in (0,1)]
    assert max(len(cs) for cs,y in leaves)==d
    assert profile==([8,7] if d==4 else [7,7])
    textblock=txt.split(f'Budget {d}; ordered query paths -> output:',1)[1].split('Paths retain',1)[0]
    textleaves=[]
    for line in textblock.splitlines():
        if '->' in line:textleaves.append(([(int(i),int(b)) for i,b in re.findall(r'x(\d+)=(\d)',line)],int(line.split('->')[1])))
    assert textleaves==leaves
    results[d]={'profile':profile,'depth':d,'assignments':32,'text_tex_identical_ordered_paths':True,'full_error':str(2*(1-Fraction(1,max(profile))))}
assert Fraction(7,4)-Fraction(12,7)==Fraction(1,28)
labels=re.findall(r'\\label\{([^}]+)\}',t)
assert len(labels)==len(set(labels))
refs=re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',t)
assert set(refs)<=set(labels)
bib=(p/'references.bib').read_text(); keys=re.findall(r'@\w+\{([^,]+)',bib)
assert len(keys)==len(set(keys))
cites=[k for cs in re.findall(r'\\cite\{([^}]+)\}',t) for k in cs.split(',')]
assert set(cites)<=set(keys)
prior=json.loads((p/'PRIOR_HASHES.json').read_text())
failures=[name for name,h in prior.items() if hashlib.sha256((p.parent/name).read_bytes()).hexdigest()!=h]
assert not failures,failures
bad_tokens=['∈f','→prule','| rule','hextends','\\Phi','\\Psi','\\dim','\\bigcup','\\longmapsto','\\times']
assert not [s for s in bad_tokens if s in txt]
out={'status':'PASS','tex_witnesses':results,'labels_unique':len(labels),'resolved_refs':len(refs),'bibliography_keys':keys,'prior_files_hash_verified':len(prior),'bad_text_tokens_absent':bad_tokens,'tex_sha256':hashlib.sha256((p/'manuscript.tex').read_bytes()).hexdigest(),'text_sha256':hashlib.sha256((p/'manuscript.txt').read_bytes()).hexdigest()}
(p/'audit/final_source_witness_results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
