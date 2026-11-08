from pathlib import Path
import hashlib, html, json, re, shutil, zipfile

out=Path(__file__).resolve().parents[1]
root=out.parents[1]
report=(out/'report.txt').read_text(encoding='utf-8')
checks=json.loads((out/'checks/results.json').read_text(encoding='utf-8'))
assert checks['status']=='PASS'
old=checks['inherited_sha256']
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in old.items())
review=json.loads((out/'reviews/reviewer_checks.json').read_text(encoding='utf-8'))

def inline(s):
    s=html.escape(s)
    return re.sub(r'https://[^\s<]+',lambda m:'<a href="'+m[0]+'">'+m[0]+'</a>',s)

blocks=[]
for block in report.split('\n\n'):
    lines=block.splitlines()
    if not lines: continue
    if len(lines)==1 and (re.match(r'^\d+\. ',block) or block=='RESULT'):
        blocks.append('<h2>'+inline(block)+'</h2>')
    elif any(line.startswith('    ') for line in lines):
        blocks.append('<pre>'+inline(block)+'</pre>')
    else:
        blocks.append('<p>'+inline(block).replace('\n','<br>')+'</p>')
page='''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Continuity, robust memory, and trusted replacement records</title>
<style>body{font:18px/1.6 Georgia,serif;color:#172b3a;background:#f5f3ee;margin:0}
main{max-width:980px;margin:0 auto;padding:40px 28px;background:white}
h1,h2{font-family:system-ui,sans-serif;line-height:1.25}h2{margin-top:2.4em;color:#115c68}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eaf3f4;padding:16px;font-size:16px}
a{color:#096078;overflow-wrap:anywhere}p{margin:1.1em 0}header{border-bottom:3px solid #115c68}
@media print{body,main{background:white}main{padding:0;font-size:11pt}h2{break-after:avoid}pre{break-inside:avoid}}</style>
<main><header><h1>Continuity, robust memory, and trusted replacement records</h1>
<p>Final research consolidation · 4 November 2026 · Three iterations complete</p></header>'''+''.join(blocks)+'</main></html>'
(out/'report.html').write_text(page,encoding='utf-8')

inherited=json.loads((root/'outputs/iteration_02/sources/sources.json').read_text(encoding='utf-8'))
sources=[dict(s,reading_iteration='02 (inherited)') for s in inherited['sources'] if s['id'] in ('S1','S2','B1')]
sources.extend([
 dict(id='M1',title='Gedanken-experiments on Sequential Machines',url='https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf',reading='Inherited iteration 01 primary-source comparison.'),
 dict(id='P1',title='Personal Identity',url='https://www.uvm.edu/~lderosse/courses/metaph/Parfit(1971).pdf',reading='Inherited iteration 01 philosophical comparison; not reread in iteration 03.'),
 dict(id='C1',title='On Zero-Error Source Coding With Decoder Side Information',authors='P. Koulgi; E. Tuncel; S. L. Regunathan; K. Rose',year=2003,url='https://web.ece.ucsb.edu/publications/rose/pubs/pub40-T-IT1-03.pdf',reading='Primary-source antecedent inspected in iteration 01; citation checked in current review.'),
 dict(id='C2',title='Side Information Design in Zero-Error Coding for Computing',authors='Nicolas Charpenay; Mael Le Treust; Aline Roumy',year=2024,url='https://pmc.ncbi.nlm.nih.gov/articles/PMC11049120/',reading='Primary full-text page retrieved; abstract, contract, Section 3.1 Definition 4 and Theorem 1 proof inspected.',role='Established functional characteristic graph and coloring equivalence; asymptotic rate objective differs from our one-shot alphabet objective.'),
 dict(id='C3',title='The zero-error side information problem and chromatic numbers',authors='H. S. Witsenhausen',year=1976,url='https://doi.org/10.1109/TIT.1976.1055607',reading='Bibliographic antecedent only; original full text not retrieved.'),
 dict(id='C4',title='A note on coloring powers of cycles',authors='Martin F. Jimenez; Mario Valencia-Pabon',url='https://www-lipn.univ-paris13.fr/~valenciapabon/papers/colpow2.pdf',reading='All three pages retrieved as text; Theorems 1 and 2 and references inspected.',role='Primary constructive paper; Theorem 1 attributes exact chromatic formula to Prowse and Woodall (2003). Original Prowse-Woodall full text not retrieved. Complete and degenerate cases proved directly here.')])
(out/'sources/sources.json').write_text(json.dumps(dict(access_date='2026-11-04',sources=sources,novelty='No certified historical novelty; targeted comparison, not exhaustive literature review.'),indent=2),encoding='utf-8')

summary=dict(status='complete',iteration=3,authorized_iterations=3,
 assumptions=['finite deterministic action','all pairs G x H possible','nonempty public H','encoder knows F, not q','trusted deterministic record','decoder observes final quotient y','one-shot exact old-state recovery'],
 minimum_symbols='chi(Gamma_H), edge(g,k) iff exists distinct q,r in H with g(q)=k(r)',
 cyclic_interval_formula='ceil(n/floor(n/h))',full_support_formula='|G| for the image permutation group',
 examples=checks['examples'],proof_status='Complete under stated contract',
 novelty_status='Characteristic graph and cycle-power formula established; synthesis priority unestablished',
 check_counts={k:v for k,v in checks.items() if k.endswith(('_6','_4','_40','_12'))},
 independent_review='PASS; separate AI reviewer, not external peer review',
 independent_check_counts=dict(interval_cases=78,arbitrary_promises=247,encoder_comparisons=8967),
 preservation=dict(tracked_files=len(old),sha256_verified=True),
 video='Six-minute storyboard in report; no video rendered',
 remaining_required_work=[],next_recommendation='Stop; no fourth iteration. External review only if publication is contemplated.')
(out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')

context=out/'inherited';context.mkdir(exist_ok=True)
for iteration in ('01','02'):
    source=root/f'outputs/iteration_{iteration}/report.txt'
    shutil.copyfile(source,context/f'iteration_{iteration}_report.txt')
    assert source.read_bytes()==(context/f'iteration_{iteration}_report.txt').read_bytes()
(out/'README.txt').write_text('Start with report.html or report.txt. summary.json is the machine-readable result.\nChecks use Python standard library only: python checks/check.py; python reviews/reviewer_checks.py.\nRun them from the original task directory if preserving the original checks/results.json path metadata is important.\nThe independent script and review are in reviews/. The final report includes a storyboard, not a produced video.\nInherited reports are byte-identical convenience copies. Original files were not modified.\nSHA256SUMS.txt covers all included files except itself and the ZIP; the ZIP contains the manifest.\nNo fourth research iteration is authorized or started.\n',encoding='utf-8')
files=sorted(p for p in out.rglob('*') if p.is_file() and p.name not in ('SHA256SUMS.txt','research-bundle.zip'))
manifest=''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(out).as_posix()+'\n' for p in files)
(out/'SHA256SUMS.txt').write_text(manifest,encoding='utf-8')
with zipfile.ZipFile(out/'research-bundle.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in files+[out/'SHA256SUMS.txt']:z.write(p,p.relative_to(out).as_posix())
with zipfile.ZipFile(out/'research-bundle.zip') as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(files)+1
    for p in files:assert z.read(p.relative_to(out).as_posix())==p.read_bytes()
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in old.items())
assert '<h2>5.' in page and page.count('<main>')==page.count('</main>')==1
print(json.dumps(dict(status='PASS',report_words=len(report.split()),archive_files=len(files)+1,earlier_files_unchanged=len(old),archive_bytes=(out/'research-bundle.zip').stat().st_size),indent=2))
