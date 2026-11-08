"""Check preservation, record provenance, and bundle new results with dependencies."""
from pathlib import Path
from hashlib import sha256
import json,zipfile

ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'iteration_01'
bundle=ROOT/'iteration_02_bundle.zip'

def digest(p): return sha256(p.read_bytes()).hexdigest()

old_manifest=json.loads((OLD/'file-manifest.json').read_text())
assert all(digest(OLD/r['path'])==r['sha256'] for r in old_manifest)
expected={Path(r['path']).as_posix() for r in old_manifest}|{'file-manifest.json'}
actual={p.relative_to(OLD).as_posix() for p in OLD.rglob('*') if p.is_file()}
assert actual==expected, ('Unexpected changes under iteration_01',actual^expected)
preservation={'iteration01_files_checked':len(actual),'all_original_hashes_match':True,
              'no_added_or_removed_iteration01_files':True,'old_manifest_sha256':digest(OLD/'file-manifest.json')}
(ROOT/'preservation.json').write_text(json.dumps(preservation,indent=2))

sources=[
 {'title':'Observation Refinement v0.5, 29 September 2026',
  'url':'https://www.b-theory.com/manuscripts-html/observation-refinement/',
  'source_url':'https://www.b-theory.com/manuscripts-html/observation-refinement/source.zip',
  'scope':'Exact definitions and signs in sections 7-9 and Question 19.1; fresh source archive byte-identical.',
  'snapshot':'sources/observation-refinement-source.zip'},
 {'title':'Hatcher, Algebraic Topology, Chapter 2',
  'url':'https://pi.math.cornell.edu/~hatcher/AT/ATch2.pdf',
  'scope':'Primary online text: Proposition 2.7, reduced Mayer-Vietoris, suspension and Moore-space antecedents.'},
 {'title':'Chacholski, Jin, Scolamiero, Tombari (2021)',
  'url':'https://link.springer.com/article/10.1007/s41468-021-00066-2',
  'scope':'Primary full text: Definition 5.1, Corollaries 5.2/7.2, Theorem 8.6.',
  'preserved_snapshot':'../iteration_01/sources/chacholski-et-al-2021.html'},
 {'title':'Dey, Hirani, Krishnamoorthy (2011)',
  'url':'https://arxiv.org/html/1001.0338v3',
  'scope':'Primary full text: relative torsion and total unimodularity, Theorem 5.2.',
  'preserved_snapshot':'../iteration_01/sources/dey-hirani-krishnamoorthy-2011.html'}]
for s in sources:
    s['access_date']='2026-11-04'; s['timezone']='Asia/Bangkok'
    path=s.get('snapshot',s.get('preserved_snapshot'))
    if path: s['sha256']=digest(ROOT/path)
(ROOT/'source-inventory.json').write_text(json.dumps({'sources':sources,
 'searches':['poset secondary primitivity homology','K2,2 available homology','spectral sequence component primitive H_0'],
 'priority_status':'Limited targeted comparison only; no historical priority determination.'},indent=2))

files=[p for p in ROOT.rglob('*') if p.is_file() and p not in [bundle,ROOT/'file-manifest.json'] and '__pycache__' not in p.parts]
(ROOT/'file-manifest.json').write_text(json.dumps([{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(files)],indent=2))
files.append(ROOT/'file-manifest.json')
with zipfile.ZipFile(bundle,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in files: z.write(p,Path('iteration_02')/p.relative_to(ROOT))
    for p in sorted(OLD.rglob('*')):
        if p.is_file(): z.write(p,Path('iteration_01')/p.relative_to(OLD))
with zipfile.ZipFile(bundle) as z: assert z.testzip() is None
print(json.dumps({'preservation':preservation,'new_deliverable_files':len(files),'bundle':str(bundle),'bundle_bytes':bundle.stat().st_size},indent=2))
