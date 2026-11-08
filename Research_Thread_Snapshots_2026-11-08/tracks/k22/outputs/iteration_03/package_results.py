"""Render the text report, verify preservation, record provenance and package.
All historical files are read only. No network, Git or external writes.
"""
from pathlib import Path
from hashlib import sha256
import html
import json
import re
import zipfile

ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent
BEFORE=ROOT/'prior-artifacts-before.json'
BUNDLE=ROOT/'iteration_03_bundle.zip'

def digest(p): return sha256(p.read_bytes()).hexdigest()

def main():
    before=json.loads(BEFORE.read_text())
    for path,h in before.items():
        assert digest(OUT/path)==h, ('Prior file changed',path)
    folders=['iteration_01','iteration_02']
    actual={p.relative_to(OUT).as_posix() for name in folders for p in (OUT/name).rglob('*') if p.is_file()}
    expected={p for p in before if p.split('/')[0] in folders}
    assert actual==expected, ('Historical inventory changed',actual^expected)
    preservation={'tracked_prior_files':len(before),
      'historical_directory_files':len(actual),
      'all_prior_hashes_match':True,'no_historical_added_or_removed_files':True,
      'baseline_note':'Iteration 01/02 baseline captured before iteration03 writes; the unchanged top-level iteration01 archive was added when final packaging was prepared.',
      'prior_manifest_sha256':{name:digest(OUT/name/'file-manifest.json') for name in folders}}
    (ROOT/'preservation.json').write_text(json.dumps(preservation,indent=2))

    identity={}
    for name in ['rp2','moore_k2','moore_k3','moore_k4','moore_k5']:
        identity[name]={}
        for f in ['link_matrices.json','relative_matrix.json','zigzag.json']:
            p=ROOT/'certificates'/name/f
            old=OUT/'iteration_01/certificates'/name/f
            assert p.read_bytes()==old.read_bytes()
            identity[name][f]={'byte_identical':True,'sha256':digest(p)}
    (ROOT/'diagram-identity.json').write_text(json.dumps(identity,indent=2))

    previous=json.loads((OUT/'iteration_02/source-inventory.json').read_text())
    sources=previous['sources']
    for s in sources:
        if 'snapshot' in s:
            s['preserved_snapshot']='../iteration_02/'+s.pop('snapshot')
    sources.append({'title':'Barmak and Minian, Simple homotopy types and finite spaces (2008)',
       'url':'https://mate.dm.uba.ar/~jbarmak/simplerevisedversion.pdf',
       'reading_url':'https://webhomes.maths.ed.ac.uk/~v1ranick/papers/barmak3.pdf',
       'doi':'10.1016/j.aim.2007.11.019','scope':'Sections 2.1-2.3: order homotopy, beat points and induced order-complex homotopies.',
       'snapshot':'sources/barmak-minian-simple-homotopy.pdf',
       'sha256':digest(ROOT/'sources/barmak-minian-simple-homotopy.pdf'),
       'access_date':'2026-11-04','timezone':'Asia/Bangkok'})
    (ROOT/'source-inventory.json').write_text(json.dumps({'sources':sources,
      'searches':['poset two level observation refinement projection forbidden edges order complex homotopy',
        'simplicial complex delete four edges complete bipartite relative homology torsion spectral sequence',
        'Stong finite topological spaces beat point contractible poset upper set least element Barmak',
        'K2,2 secondary torsion poset','observation refinement torsion'],
      'priority_status':'Limited targeted comparison; no historical priority determination.',
      'access_limits':'Author-hosted PDF web reader timed out; ordinary verified HTTPS succeeded and university mirror primary text was read.'},indent=2))

    text=(ROOT/'report.txt').read_text(encoding='utf-8')
    blocks=text.split('\n\n')
    content=[]; toc=[]
    for block in blocks:
        block=block.strip('\r\n')
        if not block.strip(): continue
        esc=html.escape(block)
        esc=re.sub(r'https://[^\s<>]+',lambda m:'<a href="'+m[0]+'">'+m[0]+'</a>',esc)
        if re.match(r'^\d+\. [A-Z]',block) and '\n' not in block:
            num=block.split('.')[0]; toc.append('<a href="#s'+num+'">'+html.escape(block)+'</a>')
            content.append('<h2 id="s'+num+'">'+esc+'</h2>')
        elif block=='RESULT': content.append('<h2>Result</h2>')
        elif block.startswith('INTEGRAL K2,2'):
            title,subtitle=esc.split('\n',1)
            content.append('<h1>'+title+'</h1><p class="meta">'+subtitle+'</p>')
        elif any(line.startswith('    ') for line in block.splitlines()):
            content.append('<pre>'+esc+'</pre>')
        else: content.append('<p>'+esc.replace('\n','\n')+'</p>')
    doc='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Integral K2,2 secondary maps — final research report</title><style>
body{margin:0;background:#fbfaf7;color:#20333b;font:18px/1.65 Georgia,serif}main{max-width:1000px;margin:auto;padding:52px 32px 90px}h1,h2,nav,.meta{font-family:system-ui,sans-serif}h1{font-size:34px;line-height:1.2}h2{margin-top:42px;border-top:1px solid #ccd4d5;padding-top:20px;font-size:23px}p{white-space:pre-line}pre{overflow:auto;white-space:pre-wrap;background:#eef2f2;border-left:3px solid #317c82;padding:16px;font:14px/1.6 Consolas,monospace}a{color:#116771;overflow-wrap:anywhere}nav{font-size:13px;padding:16px;background:#e7eeee}nav a{display:block}.meta{font-size:14px;color:#52666d}@media print{body{font-size:11pt}main{padding:0}nav{display:none}h2{break-after:avoid}pre{font-size:9pt}}</style></head><body><main>'''
    doc+=''.join(content[:2])+'<nav>'+''.join(toc)+'</nav>'+''.join(content[2:])+'</main></body></html>'
    (ROOT/'report.html').write_text(doc,encoding='utf-8')

    files=[p for p in ROOT.rglob('*') if p.is_file() and p not in [BUNDLE,ROOT/'file-manifest.json'] and '__pycache__' not in p.parts]
    (ROOT/'file-manifest.json').write_text(json.dumps([{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(files)],indent=2))
    files.append(ROOT/'file-manifest.json')
    with zipfile.ZipFile(BUNDLE,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(files): z.write(p,Path('iteration_03')/p.relative_to(ROOT))
        for name in folders:
            for p in sorted((OUT/name).rglob('*')):
                if p.is_file(): z.write(p,Path(name)/p.relative_to(OUT/name))
        oldzip=OUT/'k22-iteration-01.zip'
        if oldzip.exists(): z.write(oldzip,oldzip.name)
    with zipfile.ZipFile(BUNDLE) as z: assert z.testzip() is None
    print(json.dumps({'preservation':preservation,'new_files':len(files),'bundle_bytes':BUNDLE.stat().st_size},indent=2))

if __name__=='__main__': main()
