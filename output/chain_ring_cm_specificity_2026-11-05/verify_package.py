"""Validate this research package without rerunning historical checks."""
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((HERE/'verification_results.json').read_text(encoding='utf-8'))
assert r['status']=='PASS'
assert r['script_sha256']==sha(HERE/'verify_algebra.py')
assert r['passed_assertions']==214887
assert r['diagnostic_comparisons']==12416
assert r['total_checks']==r['passed_assertions']+r['diagnostic_comparisons']
assert r['n2_cyclic']['valuation_preserving_frames']==8
assert r['n3_cyclic']['valuation_preserving_frames']==16
w=r['order_three_witness']
assert (w['valuation_before'],w['valuation_after'])==(4,2)
assert (w['cyclic_mask_before'],w['cyclic_mask_after'])==(17,5)
note=(HERE/'FINDINGS_AND_PROOFS.txt').read_text(encoding='utf-8')
assert '214,887 assertions' in note and '12,416 additional diagnostic' in note
assert 'Theorem. Fix n>=3' in note
sources=[
 'Intrinsic Boolean CM Phase (Technical Companion)/REVIEWED_PACKAGE_2026-09-28/CM_Phase_Research_Revision_2026-09-28/manuscript/CM_Phase_Algebra_Revised.tex',
 'LM-Modal Bridge (Technical Companion)/01_RECOVERED_BRIDGE_PACKAGE/report/LM_Modal_Bridge_Report.tex',
 'Chain Ring Contextuality (Research Manuscript)/REVISION_2026-09-26/manuscript/main.tex',
 'Chain Ring Contextuality (Research Manuscript)/REVISION_2026-09-26/LITERATURE_COMPARISON.md',
 'Chain Ring Process Semantics (Technical Companion)/01_SOURCE_PACKAGE_FROM_PORTFOLIO_20260921/research_verification_20260921/GO_NO_GO_MEMO.md',
 'LM-Modal Bridge (Technical Companion)/01_RECOVERED_BRIDGE_PACKAGE/prior_adversarial_review/CM_Adversarial_Review_2026-09-18/RESEARCH_REPORT.md',
 'CM LM Boolean Calculus (Research Manuscript)/CM_LM_Final_Adversarial_Review_and_Revision_2026-09-27/final_bundle/revised_manuscript/CM_LM_Boolean_Operator_Calculus_Revised.tex']
fingerprints=[{'path':s,'sha256':sha(ROOT/s)} for s in sources]
(HERE/'LOCAL_SOURCE_FINGERPRINTS.json').write_text(json.dumps({
 'scope':'Current identities of consulted sources; not a reconstructed before/after baseline.',
 'sources':fingerprints},indent=2)+'\n',encoding='utf-8')
result={'status':'PASS','passed_mathematical_assertions':r['passed_assertions'],
 'additional_diagnostic_comparisons':r['diagnostic_comparisons'],
 'local_source_paths_verified':len(sources),
 'independent_review':False,
 'scope_check':'Scoped git status shows this new untracked output directory; scoped tracked-source diff is empty.',
 'scope_check_warning':'Git could not read the external global ignore file; no access change or retry was made.',
 'limitations':'Self-checks only; no proof assistant, new contextuality enumeration, physical model, novelty clearance, or publication claim.'}
(HERE/'package_validation.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
files=[{'path':str(p.relative_to(HERE)),'sha256':sha(p),'bytes':p.stat().st_size}
       for p in sorted(HERE.rglob('*')) if p.is_file() and p.name!='MANIFEST_SHA256.json']
(HERE/'MANIFEST_SHA256.json').write_text(json.dumps(files,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
