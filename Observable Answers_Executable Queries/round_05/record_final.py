"""Freeze final receipt after independent audit. Never runs a compiler."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
from verify_final import run
H=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert (H/'FINAL_INDEPENDENT_AUDIT.txt').exists(),'Audit must finish before recording.'
checks=run()
(H/'FINAL_CHECKS.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf-8')
files={str(p.relative_to(H)).replace('\\','/'):sha(p) for p in H.rglob('*') if p.is_file() and p.name!='ROUND_RECORD_AND_RECEIPT.json' and '__pycache__' not in p.parts}
record={
 'round':5,'program_rounds':5,'status':'complete, source edition; stop',
 'utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,
 'title':'Observable Contracts and Executable Acquisition for CM/LM Programs',
 'version':'1.0','entry_point':'draft/main.tex','reading_copy':'READING_COPY.txt',
 'decision':'Technical companion/synthesis; no substantive new standalone optimization result established.',
 'review':'Round4 hostile AI review minor revision, no fatal/major within scope; R1-R6 response and fresh final independent audit retained.',
 'reporting_correction':'Round4 final chat answer described older BDD feasibility; ledger corrects actual round4 work. No old counts relabeled.',
 'new_author_checks':checks,
 'certificate_suite':'Exactly five valid fixtures and nineteen rejected corruptions, byte-identical to round4. Audit additions separately labeled.',
 'preservation':'All30 prior-round files match round5-start snapshot; round1/2/3 receipt hashes validated. Round4 had no completed receipt; snapshot is not retroactive.',
 'compile':{'attempted_this_round':False,'prior_failure':'MiKTeX texmfroot.cpp:238 exit3221225477; bundled fallback WinError5 exit127, before source compilation.','pdf_created':False,'layout_verified':False},
 'limits':['Exact finite tests and self-contained mathematical proofs, not formal verification or human peer review.','No stable public CM manuscript citation supplied.','Targeted literature inspection with full-text access limitations; not exhaustive novelty clearance.','No full Tensor Logic integration, learned embedding certification or runtime speedup demonstrated.'],
 'authorization':'Local reversible workspace edits and reads only; no Git, publication/external messages, credentials, security changes, paid compute or production operations.',
 'next':'Stop after five rounds. No sixth round or additional thread launched.',
 'files_sha256':files}
(H/'ROUND_RECORD_AND_RECEIPT.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
print('PASS: final source package recorded; run verify_final.py to validate frozen receipt.')
