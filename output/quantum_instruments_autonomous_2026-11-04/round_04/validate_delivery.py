"""Static delivery checks only: no compiler and no modification of frozen input."""
from pathlib import Path
import json,hashlib,re
p=Path(__file__).parent
f=p/'frozen_v1'
manifest=json.loads((f/'MANIFEST_SHA256.json').read_text(encoding='utf-8-sig'))
for entry in manifest:
    q=f/entry['path']
    assert hashlib.sha256(q.read_bytes()).hexdigest()==entry['sha256']
txt=(p/'draft.txt').read_text()
tex=(p/'draft.tex').read_text()
bib=(p/'references.bib').read_text()
keys=set(re.findall(r'@\w+\{([^,]+),',bib))
used={k for s in re.findall(r'\\(?:no)?cite\{([^}]+)\}',tex) for k in s.split(',')}
assert used<=keys and len(keys)==5
assert tex.count(r'\begin{document}')==tex.count(r'\end{document}')==1
assert tex.count(r'\begin{quote}')==tex.count(r'\end{quote}')
assert 'PDF compilation and layout unverified' in tex
data=json.loads((p/'verification/verification_results.json').read_text())
example=data['n5_counterexamples']['depth_tradeoff']
for x,y in enumerate(example['truth_lsb_first']):
    assert f'{x:2d} | {x:05b} | {y}' in txt
for d in ['4','5']:
    tree=example['budgets'][d]['trees'][0]
    paths={}
    for x,y in enumerate(example['truth_lsb_first']):
        node=tree; path=[]
        while 'query' in node:
            i=node['query']; bit=(x>>i)&1
            path.append((i,bit));node=node['one' if bit else 'zero']
        assert node['out']==y and len(path)<=int(d)
        paths[tuple(path)]=y
    for path,y in paths.items():
        assert ', '.join(f'x{i}={b}' for i,b in path)+f' -> {y}' in txt
out={'status':'PASS','frozen_hashes_checked':len(manifest),'bibliography_keys':len(keys),
     'truth_table_rows':32,'witness_input_evaluations':64,
     'scope':'Static structure, citations, table/path agreement and immutable frozen hashes only. No LaTeX compilation, PDF/layout validation or new general mathematical certification.'}
(p/'delivery_validation.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
