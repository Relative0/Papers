"""Relevant final artifact checks; no compiler, network, or earlier-file writes."""
from pathlib import Path
import json,re,hashlib
p=Path(__file__).parent;base=p.parent
prior=json.loads((p/'PRIOR_HASHES.json').read_text())
changed=[name for name,digest in prior.items() if hashlib.sha256((base/name).read_bytes()).hexdigest()!=digest]
assert not changed,changed
(p/'preservation_results.json').write_text(json.dumps({'status':'PASS','earlier_files_checked':len(prior),'changed':changed,'scope':'All inventoried files in rounds1-4, including frozen_v1 and unedited hostile report.'},indent=2)+'\n')
tex=(p/'manuscript.tex').read_text();tables=(p/'witness_tables.tex').read_text();txt=(p/'manuscript.txt').read_text(encoding='utf-8')
labels=re.findall(r'\\label\{([^}]+)\}',tex)
assert len(labels)==len(set(labels))
refs=re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',tex)
assert set(refs)<=set(labels)
keys=set(re.findall(r'@\w+\{([^,]+),',(p/'references.bib').read_text()))
assert {k for group in re.findall(r'\\cite\{([^}]+)\}',tex) for k in group.split(',')}<=keys
labelmap=json.loads((p/'label_map.json').read_text())
assert labelmap['eq:objective']=='6' and labelmap['eq:recovery']=='7'
assert labelmap['thm:recovery']=='2' and labelmap['thm:linear']=='4'
for bad in ['∈f','→prule',' | rule','hextends','\\','| =']:
    assert bad not in txt,repr(bad)
assert 'inf_' in txt and r'\inf_{\mathcal R' in tex
for phrase in ['finite-outcome','full diamond','inaccessible','reference','standalone','canonical']:
    assert phrase.lower() in tex.lower()
# Basic delimiter sanity is explicitly not a LaTeX compilation.
for content in [tex,tables]:
    stack=[]
    for i,c in enumerate(content):
        if c in '{}' and (i==0 or content[i-1]!='\\'):
            if c=='{':stack.append(i)
            else:assert stack;stack.pop()
    assert not stack
    assert len(re.findall(r'(?<!\\)\$',content))%2==0
    starts=re.findall(r'\\begin\{([^}]+)\}',content);ends=re.findall(r'\\end\{([^}]+)\}',content)
    assert sorted(starts)==sorted(ends)
F={4,6,8,10,14,17,18,19,20,22,24,25,30,31}
for x in range(32):
    y=int(x in F)
    assert f'{x:2d} | {x:05b} | {y}' in txt
    assert f'{x} & {x:05b} & {y}' in tables
path_counts={}
for budget,want in [(4,[8,7]),(5,[7,7])]:
    block=txt.split(f'Budget {budget}; ordered query paths -> output:',1)[1].split('Paths retain',1)[0]
    leaves=[]
    for line in block.splitlines():
        if '->' in line:
            path=[(int(i),int(b)) for i,b in re.findall(r'x(\d)=(\d)',line)]; y=int(line.split('->')[1]);leaves.append((path,y))
            mathpath=', '.join('x_{'+str(i)+'}='+str(b) for i,b in path)
            assert '$'+mathpath+f'$ & {y}' in tables
    for x in range(32):assert [y for path,y in leaves if all((x>>i)&1==b for i,b in path)]==[int(x in F)]
    assert [sum(y==j for path,y in leaves) for j in (0,1)]==want
    assert max(map(lambda a:len(a[0]),leaves))==budget
    path_counts[str(budget)]={'profile':want,'inputs':32}
out={'status':'PASS','labels':len(labels),'references':len(refs),'bibliography_keys':len(keys),'truth_table_rows':32,'witnesses':path_counts,'earlier_files_preserved':len(prior),'scope':'Static labels, delimiters, table/path equivalence and preservation. No compiler/PDF, channel SDP, human peer review or formal proof verification.'}
(p/'validation_results.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
