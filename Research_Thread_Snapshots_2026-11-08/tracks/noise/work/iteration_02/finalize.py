from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parents[2]
out=root/'outputs/iteration_02'
report=(out/'report.txt').read_text()
sources=json.loads((out/'sources.json').read_text())
for s in sources['sources']:assert s['url'] in report
verification=json.loads((out/'verification.json').read_text())
assert verification['status']=='PASS' and verification['exact_primal_dual_certificates']==42
for name,count in [('risk_curve_n3.json',6),('cost_curve_n3.json',7)]:
    assert len(json.loads((out/name).read_text())['segments'])==count
preserved=json.loads((out/'preservation_check.json').read_text())
for x in preserved:
    assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
manifest={
    'iteration':2,'planned_iterations':3,'date':'2026-11-04','timezone':'Asia/Bangkok',
    'scope':'Known finite BSC model, horizon-three exact slices, selected horizon-four exact comparisons; no larger-horizon solution claimed.',
    'authorization':'Scoped local research. All created or modified files are in work/iteration_02 or outputs/iteration_02. No Git commands, publication, external messages, paid API, GPU, credentials or security changes.',
    'prior_iteration_preservation':'Five original deliverable hashes matched iteration_01/provenance.json; prior files read only.',
    'verification':verification,
    'source_access':'Primary URLs and reading locators in sources.json; no source-text redistribution.',
    'audit':'Independent internal AI review in independent_ai_audit.txt; not external peer review.',
    'files':[{'path':str(p.resolve()),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(out.iterdir()) if p.is_file() and p.name!='manifest.json']
}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'report_words':len(report.split()),'exact_certificates':42,'segments':[6,7],'prior_artifact_hashes_verified':len(preserved),'deliverable_files':len(manifest['files'])+1}))
